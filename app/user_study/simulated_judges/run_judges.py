"""Simulated user study with independent LLM judges (NOT human participants).

Each of the 9 simulated personas (name, profile, rules only) is role-played by an
LLM judge on the same 72 blind A/B trials as the earlier simulated pilot
(plans.json). Judges see text only: the request facts and each response's action,
reasoning and own photo assessment. System names are never shown.

Usage (from the repo root):
    uv run --project app/backend python -I app/user_study/simulated_judges/run_judges.py [run|report]

`run` calls the judges (resumes from existing output files) and then writes the
report; `report` only rebuilds RESULTS.md from the saved responses.
API keys are read from app/.env (CHAT_API_KEY, CHAT_API_KEY_2..4) and never printed.
"""

from __future__ import annotations

import asyncio
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ITEMS = REPO / "app/frontend/public/user-study/items.json"
PERSONAS = REPO / "app/user_study/simulated_pilot/personas.json"
PLANS = REPO / "app/user_study/simulated_pilot/plans.json"
ENV = REPO / "app/.env"
BASE_URL = "https://api.groq.com/openai/v1"

JUDGES = [
    {"key": "gpt_oss_20b", "model": "openai/gpt-oss-20b",
     "extra_body": {"reasoning_effort": "low"}, "out": "responses_gpt_oss_20b.json",
     "give_up_after_s": 600},
    {"key": "qwen", "model": "qwen/qwen3.8-27b",
     "extra_body": {"reasoning_effort": "none"}, "out": "responses_qwen.json",
     "give_up_after_s": 120},
]
SYSTEMS = ["qwen", "gpt_oss", "single"]
SYSTEM_LABEL = {"qwen": "Pipeline (Qwen)", "gpt_oss": "Pipeline (gpt-oss-120b)",
                "single": "Single prompt (Qwen)"}
CONCURRENCY = 5
BETTER = {"a", "b", "tie", "both_bad"}
TRUST = {"a", "b", "tie", "neither"}


# ---------------------------------------------------------------- inputs

def load_keys() -> list[str]:
    names = ["CHAT_API_KEY", "CHAT_API_KEY_2", "CHAT_API_KEY_3", "CHAT_API_KEY_4"]
    found: dict[str, str] = {}
    for line in ENV.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if name in names and value:
            found[name] = value
    return [found[n] for n in names if n in found]


def load_inputs():
    items = {it["id"]: it for it in json.loads(ITEMS.read_text())["items"]}
    personas = {p["id"]: {"id": p["id"], "name": p["name"], "profile": p["profile"],
                          "rules": p["rules"]}  # the "answers" field is ignored on purpose
                for p in json.loads(PERSONAS.read_text())["personas"]}
    plans = json.loads(PLANS.read_text())
    trials = [(int(pid), t) for pid, ts in plans.items() for t in ts]
    return items, personas, trials


# ---------------------------------------------------------------- prompts

def system_prompt(p: dict) -> str:
    return (
        f"You are role-playing {p['name']}, a participant in a blind user study.\n"
        f"Who you are: {p['profile']}\n"
        f"How you judge: {p['rules']}\n\n"
        "In the study you compare two AI-written write-ups (Response A and Response B) "
        "for an online shop's return request. Each write-up recommends an action and "
        "explains why. You do not know which systems wrote them. Stay in character and "
        "judge them the way this person would.\n\n"
        "Answer with a JSON object only:\n"
        '{"better": "a" | "b" | "tie" | "both_bad", '
        '"trust": "a" | "b" | "tie" | "neither", '
        '"comment": "<one or two sentences in your own voice>"}\n'
        '"better": which write-up is better overall ("tie" if about the same, '
        '"both_bad" if both are poor). "trust": which recommendation you would trust '
        'enough to act on ("tie" if both equally, "neither" if neither).'
    )


def describe_response(r: dict) -> str:
    photo = r.get("photo") or "No photo assessment given."
    return f"Action: {r['action']}\nReasoning: {r['reasoning']}\nPhoto check: {photo}"


def user_prompt(item: dict, a: str, b: str) -> str:
    f = item["facts"]
    photo = ("Yes, the customer attached a photo (you cannot see it; rely on what each "
             "response says about it)." if item.get("photo") else "No photo attached.")
    return (
        "Return request\n"
        f"- Product: {f['product']}\n"
        f"- Price: ${f['price']:.2f}\n"
        f"- Reason given: {f['reason']}\n"
        f"- Customer note: {f['note']}\n"
        f"- Days since delivery: {f['days']} (returns allowed up to day 30)\n"
        f"- Account age: {f['account_days']} days\n"
        f"- Past orders: {f['orders']}\n"
        f"- Past returns: {f['returns']}\n"
        f"- Returns in the last 30 days: {f['recent']}\n"
        f"- Photo: {photo}\n\n"
        f"Response A\n{describe_response(item['responses'][a])}\n\n"
        f"Response B\n{describe_response(item['responses'][b])}\n\n"
        "Which is better, and which would you trust? Reply with the JSON object only."
    )


def parse(text: str | None) -> dict | None:
    if not text:
        return None
    text = text.strip()
    if "{" in text:
        text = text[text.find("{"): text.rfind("}") + 1]
    try:
        d = json.loads(text)
    except json.JSONDecodeError:
        return None
    better = str(d.get("better", "")).strip().lower()
    trust = str(d.get("trust", "")).strip().lower()
    comment = d.get("comment")
    if better not in BETTER or trust not in TRUST or not isinstance(comment, str):
        return None
    return {"better": better, "trust": trust, "comment": comment.strip()}


# ---------------------------------------------------------------- calling

class DailyCapHit(Exception):
    pass


class KeyPool:
    """Round-robin over separate Groq orgs; a key that hits a daily cap is dropped."""

    def __init__(self, keys: list[str]):
        from openai import AsyncOpenAI
        self.clients = [AsyncOpenAI(api_key=k, base_url=BASE_URL, max_retries=0,
                                    timeout=60) for k in keys]
        self.dead: set[int] = set()
        self.next = 0

    def pick(self) -> int:
        alive = [i for i in range(len(self.clients)) if i not in self.dead]
        if not alive:
            raise DailyCapHit("all keys hit the daily cap")
        i = alive[self.next % len(alive)]
        self.next += 1
        return i


async def call_judge(pool: KeyPool, judge: dict, sys_p: str, usr_p: str,
                     deadline: float) -> dict | None:
    from openai import APIStatusError, APIConnectionError, APITimeoutError
    invalid = 0
    attempt = 0
    while time.monotonic() < deadline:
        i = pool.pick()
        try:
            resp = await pool.clients[i].chat.completions.create(
                model=judge["model"],
                messages=[{"role": "system", "content": sys_p},
                          {"role": "user", "content": usr_p}],
                temperature=0,
                max_completion_tokens=400,
                response_format={"type": "json_object"},
                extra_body=judge["extra_body"],
            )
        except APIStatusError as e:
            msg = str(e).lower()
            if e.status_code == 429 and ("per day" in msg or "tpd" in msg or "rpd" in msg):
                pool.dead.add(i)
                continue
            if e.status_code in (429, 500, 502, 503) or (
                    e.status_code == 400 and "json" in msg and invalid == 0):
                # rate limit / transient / json_validate_failed: back off, try another key
                if e.status_code == 400:
                    invalid += 1
                attempt += 1
                await asyncio.sleep(min(2 ** attempt, 20) + random.random())
                continue
            print(f"  [{judge['key']}] error {e.status_code}: {str(e)[:160]}")
            return None
        except (APIConnectionError, APITimeoutError):
            attempt += 1
            await asyncio.sleep(min(2 ** attempt, 20))
            continue
        out = parse(resp.choices[0].message.content)
        if out:
            return out
        invalid += 1
        if invalid >= 2:
            return None
    return None


async def run_judge(judge: dict, keys: list[str], items, personas, trials) -> dict:
    out_path = HERE / judge["out"]
    done = json.loads(out_path.read_text()) if out_path.exists() else []
    have = {(r["persona_id"], r["case"]) for r in done}
    todo = [(pid, t) for pid, t in trials if (pid, t["case"]) not in have]
    print(f"[{judge['key']}] {len(have)} already done, {len(todo)} to run")
    pool = KeyPool(keys)
    sem = asyncio.Semaphore(CONCURRENCY)
    deadline = time.monotonic() + judge["give_up_after_s"]
    failures: list[str] = []
    stop = {"reason": None}

    async def one(pid: int, t: dict):
        if stop["reason"]:
            return
        async with sem:
            if stop["reason"]:
                return
            p = personas[pid]
            try:
                res = await call_judge(pool, judge, system_prompt(p),
                                       user_prompt(items[t["case"]], t["a"], t["b"]),
                                       deadline)
            except DailyCapHit as e:
                stop["reason"] = str(e)
                return
            if res is None:
                failures.append(f"persona {pid} / {t['case']}")
                return
            done.append({"judge": judge["model"], "persona_id": pid,
                         "persona_name": p["name"], "case": t["case"],
                         "system_a": t["a"], "system_b": t["b"], **res})

    await asyncio.gather(*(one(pid, t) for pid, t in todo))
    order = {(pid, t["case"]): n for n, (pid, t) in enumerate(trials)}
    done.sort(key=lambda r: order[(r["persona_id"], r["case"])])
    out_path.write_text(json.dumps(done, indent=2, ensure_ascii=False) + "\n")
    if time.monotonic() >= deadline and len(done) < len(trials) and not stop["reason"]:
        stop["reason"] = f"gave up after {judge['give_up_after_s']} s"
    status = {"completed": len(done), "failed": failures, "stopped": stop["reason"]}
    print(f"[{judge['key']}] completed {len(done)}/{len(trials)}; "
          f"failed {len(failures)}; stopped: {stop['reason']}")
    return status


# ---------------------------------------------------------------- statistics

def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def sign_test(x: int, y: int) -> float:
    n = x + y
    if n == 0:
        return 1.0
    k = min(x, y)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def pct(x: float) -> str:
    return "n/a" if math.isnan(x) else f"{100 * x:.0f}%"


def fmt_p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def winner(r: dict) -> str | None:
    return {"a": r["system_a"], "b": r["system_b"]}.get(r["better"])


def system_table(rows: list[dict]) -> list[str]:
    s = {k: Counter() for k in SYSTEMS}
    for r in rows:
        a, b = r["system_a"], r["system_b"]
        for sys_, other in ((a, b), (b, a)):
            s[sys_]["shown"] += 1
        if r["better"] in ("a", "b"):
            w = winner(r)
            s[w]["win"] += 1
            s[b if w == a else a]["loss"] += 1
        else:
            s[a][r["better"]] += 1
            s[b][r["better"]] += 1
        if r["trust"] in ("a", "b"):
            s[{"a": a, "b": b}[r["trust"]]]["trusted"] += 1
        else:
            s[a]["trust_" + r["trust"]] += 1
            s[b]["trust_" + r["trust"]] += 1
    out = ["| System | Shown | Wins | Losses | Ties | Both bad | Win rate (95% CI) "
           "| Trusted alone | Trust tie | Trust neither |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for k in SYSTEMS:
        c = s[k]
        n = c["win"] + c["loss"]
        lo, hi = wilson(c["win"], n)
        rate = f"{pct(c['win'] / n)} ({pct(lo)}–{pct(hi)})" if n else "n/a"
        out.append(f"| {SYSTEM_LABEL[k]} | {c['shown']} | {c['win']} | {c['loss']} | "
                   f"{c['tie']} | {c['both_bad']} | {rate} | {c['trusted']} | "
                   f"{c['trust_tie']} | {c['trust_neither']} |")
    return out


def pair_table(rows: list[dict]) -> list[str]:
    pairs = [("qwen", "gpt_oss"), ("qwen", "single"), ("gpt_oss", "single")]
    out = ["| Pair (X vs Y) | Comparisons | X better | Y better | Tie | Both bad "
           "| p (exact sign test, ties excluded) |", "|---|---|---|---|---|---|---|"]
    for x, y in pairs:
        sub = [r for r in rows if {r["system_a"], r["system_b"]} == {x, y}]
        c = Counter()
        for r in sub:
            w = winner(r)
            c[w if w else r["better"]] += 1
        out.append(f"| {SYSTEM_LABEL[x]} vs {SYSTEM_LABEL[y]} | {len(sub)} | {c[x]} | "
                   f"{c[y]} | {c['tie']} | {c['both_bad']} | {fmt_p(sign_test(c[x], c[y]))} |")
    return out


def persona_table(rows: list[dict], personas: dict) -> list[str]:
    out = ["| Persona | Trials | Picked Qwen pipeline | Picked gpt-oss pipeline "
           "| Picked single prompt | Tie | Both bad | Trusted neither |",
           "|---|---|---|---|---|---|---|---|"]
    by = defaultdict(list)
    for r in rows:
        by[r["persona_id"]].append(r)
    for pid in sorted(by):
        rs = by[pid]
        c = Counter(winner(r) or r["better"] for r in rs)
        nn = sum(r["trust"] == "neither" for r in rs)
        out.append(f"| {pid}. {personas[pid]['name']} | {len(rs)} | {c['qwen']} | "
                   f"{c['gpt_oss']} | {c['single']} | {c['tie']} | {c['both_bad']} | {nn} |")
    return out


def win_rates(rows: list[dict]) -> dict:
    s = {k: Counter() for k in SYSTEMS}
    for r in rows:
        w = winner(r)
        if w:
            loser = r["system_b"] if w == r["system_a"] else r["system_a"]
            s[w]["w"] += 1
            s[loser]["l"] += 1
    return {k: (s[k]["w"], s[k]["w"] + s[k]["l"]) for k in SYSTEMS}


def section(title: str, rows: list[dict], personas: dict) -> list[str]:
    return [f"## {title} ({len(rows)} judgments)", "", "### Per system", "",
            *system_table(rows), "", "### Head to head", "", *pair_table(rows), "",
            "### Per persona", "", *persona_table(rows, personas), ""]


def report(personas: dict, trials, status: dict | None) -> None:
    data = {}
    for j in JUDGES:
        p = HERE / j["out"]
        data[j["key"]] = json.loads(p.read_text()) if p.exists() else []
    g, q = data["gpt_oss_20b"], data["qwen"]
    lines = [
        "# Simulated user study with LLM judges: results",
        "",
        "SIMULATED personas played by LLMs, not human participants. See README.md.",
        "",
        f"- Judge gpt-oss-20b (`openai/gpt-oss-20b`): {len(g)} of {len(trials)} trials.",
        f"- Judge Qwen (`qwen/qwen3.8-27b`): {len(q)} of {len(trials)} trials.",
    ]
    if status:
        for k, st in status.items():
            if st["failed"] or st["stopped"]:
                lines.append(f"- {k}: failed {len(st['failed'])} "
                             f"({', '.join(st['failed']) or 'none'}); "
                             f"stopped: {st['stopped'] or 'no'}.")
    lines += ["",
              "Win rate = wins / (wins + losses); ties and 'both bad' excluded. "
              "95% Wilson intervals. Sign-test p-values treat every judgment as "
              "independent, which overstates the evidence (same personas and cases "
              "repeat).", ""]
    lines += section("Judge: gpt-oss-20b", g, personas)
    if q:
        lines += section("Judge: Qwen3.8-27B", q, personas)
    lines += section("Combined (both judges)", g + q, personas)

    # self-preference
    lines += ["## Self-preference check", "",
              "The Qwen pipeline and the single prompt were written by Qwen models; the "
              "gpt-oss pipeline by gpt-oss-120b. If a judge prefers its own family, the "
              "Qwen judge should rate the Qwen-written systems higher, and gpt-oss-20b "
              "should rate the gpt-oss pipeline higher, than the other judge does.", ""]
    if q:
        wg, wq = win_rates(g), win_rates(q)
        lines += ["| System | Written by | Win rate, judge gpt-oss-20b | "
                  "Win rate, judge Qwen | Difference (Qwen - gpt-oss) |",
                  "|---|---|---|---|---|"]
        fam = {"qwen": "Qwen", "gpt_oss": "gpt-oss-120b", "single": "Qwen"}
        for k in SYSTEMS:
            (a1, n1), (a2, n2) = wg[k], wq[k]
            r1 = a1 / n1 if n1 else float("nan")
            r2 = a2 / n2 if n2 else float("nan")
            diff = "n/a" if math.isnan(r1) or math.isnan(r2) else f"{100 * (r2 - r1):+.0f} pts"
            lines.append(f"| {SYSTEM_LABEL[k]} | {fam[k]} | {pct(r1)} ({a1}/{n1}) | "
                         f"{pct(r2)} ({a2}/{n2}) | {diff} |")
        gi = {(r["persona_id"], r["case"]): r for r in g}
        both = [(gi[(r["persona_id"], r["case"])], r) for r in q
                if (r["persona_id"], r["case"]) in gi]
        agree_b = sum(x["better"] == y["better"] for x, y in both)
        agree_t = sum(x["trust"] == y["trust"] for x, y in both)
        lines += ["", f"On the {len(both)} trials both judges completed, they gave the "
                  f"same 'better' answer {agree_b} times "
                  f"({pct(agree_b / len(both)) if both else 'n/a'}) and the same 'trust' "
                  f"answer {agree_t} times "
                  f"({pct(agree_t / len(both)) if both else 'n/a'}).", ""]
    else:
        lines += ["The Qwen judge completed no trials, so the two judges cannot be "
                  "compared.", ""]

    # representative comments: per judge, a few decisive and a few 'both bad'
    lines += ["## Representative comments", ""]
    for name, rows in (("gpt-oss-20b", g), ("Qwen3.8-27B", q)):
        if not rows:
            continue
        lines.append(f"Judge {name}:")
        lines.append("")
        seen_p, picked = set(), []
        for r in rows:
            if r["persona_id"] in seen_p or not r["comment"]:
                continue
            if r["better"] in ("a", "b", "both_bad"):
                picked.append(r)
                seen_p.add(r["persona_id"])
            if len(picked) == 5:
                break
        for r in picked:
            w = winner(r)
            verdict = (f"preferred {SYSTEM_LABEL[w]} over "
                       f"{SYSTEM_LABEL[r['system_b'] if w == r['system_a'] else r['system_a']]}"
                       if w else "both bad")
            lines.append(f"- {r['persona_name']}, `{r['case']}` ({verdict}): "
                         f"\"{r['comment']}\"")
        lines.append("")
    text = "\n".join(lines)
    out = HERE / "RESULTS.md"
    out.write_text(text)
    print(f"wrote {out}")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    items, personas, trials = load_inputs()
    assert len(trials) == 72, len(trials)
    status = None
    if mode == "run":
        keys = load_keys()
        if not keys:
            sys.exit("no CHAT_API_KEY* found in app/.env")
        print(f"{len(keys)} API keys loaded")
        status = {}
        for j in JUDGES:
            status[j["key"]] = asyncio.run(run_judge(j, keys, items, personas, trials))
        (HERE / "run_status.json").write_text(json.dumps(status, indent=2) + "\n")
    elif (HERE / "run_status.json").exists():
        status = json.loads((HERE / "run_status.json").read_text())
    report(personas, trials, status)


if __name__ == "__main__":
    main()
