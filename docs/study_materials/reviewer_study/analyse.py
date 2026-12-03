"""Summarise the reviewer preference study.

Input: a JSON list of response documents exported from the study page's `responses`
collection (one per participant, as saved by review-study.html). Only submitted
responses (`done: true`) are counted. Each answer of A or B is mapped back to the
version that was shown under that letter, using the participant's own `order`.

    python3 analyse.py responses.json        # writes RESULTS.md next to this file
"""

import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
ITEMS = json.loads((HERE / "items.json").read_text())


def sign_test(a: int, b: int) -> float:
    """Two-sided exact sign test on non-tied answers."""
    n = a + b
    if n == 0:
        return 1.0
    k = min(a, b)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n
    return round(min(p, 1.0), 4)


def resolve(answer: str | None, shown_as_a: str) -> str | None:
    if answer == "same":
        return "same"
    if answer == "A":
        return shown_as_a
    if answer == "B":
        return "single" if shown_as_a == "pipeline" else "pipeline"
    return None


def tally(responses: list[dict], question: str, ids: list[str]) -> dict[str, int]:
    t = {"pipeline": 0, "single": 0, "same": 0}
    for r in responses:
        for cid in ids:
            v = resolve((r["answers"].get(cid) or {}).get(question), r["order"][cid])
            if v:
                t[v] += 1
    return t


def main(path: str) -> None:
    raw = json.loads(Path(path).read_text())
    docs = [d.get("data", d) for d in raw]
    done = [d for d in docs if d.get("done")]
    n = len(done)
    all_ids = [it["id"] for it in ITEMS]
    differ = [it["id"] for it in ITEMS if it["pipeline"]["action"] != it["single"]["action"]]
    same = [i for i in all_ids if i not in differ]

    out = [
        "# Reviewer study results" + (" (simulated pilot, not people)" if "simulated" in Path(path).name else ""),
        "",
        f"Submitted responses: **{n}** (of {len(docs)} started).",
        "",
        "Counts are answers across participants and cases. *p*: two-sided exact sign test,"
        " ties excluded.",
        "",
        "| Cases | Question | Pipeline | Single prompt | About the same | *p* |",
        "|---|---|---|---|---|---|",
    ]
    for label, ids in (("All 8", all_ids), ("Actions differ (4)", differ), ("Same action (4)", same)):
        for q, qname in (("help", "Helps more"), ("trust", "Trust more")):
            t = tally(done, q, ids)
            p = sign_test(t["pipeline"], t["single"])
            ps = "<0.001" if p < 0.001 else p
            out.append(f"| {label} | {qname} | {t['pipeline']} | {t['single']} | {t['same']} | {ps} |")

    out += ["", "## Per case (helps more / trust more)", "",
            "| Case | Pipeline action | Single action | Helps: P / S / = | Trust: P / S / = |",
            "|---|---|---|---|---|"]
    for it in ITEMS:
        h, tr = tally(done, "help", [it["id"]]), tally(done, "trust", [it["id"]])
        out.append(
            f"| `{it['id']}` | {it['pipeline']['action']} | {it['single']['action']} | "
            f"{h['pipeline']} / {h['single']} / {h['same']} | {tr['pipeline']} / {tr['single']} / {tr['same']} |"
        )

    pref = {k: sum(1 for d in done if d["overall"].get("prefer") == k) for k in ("cautious", "decisive", "mixed")}
    exp = sum(1 for d in done if d["overall"].get("experience") == "yes")
    out += ["", f"Overall preference: more cautious {pref['cautious']}, more decisive {pref['decisive']},"
            f" depends {pref['mixed']}. Returns, retail or customer-service experience: {exp} of {n}.", "",
            "## Comments", ""]
    for d in done:
        for cid in all_ids:
            c = (d["answers"].get(cid) or {}).get("comment", "").strip()
            if c:
                out.append(f"- `{cid}`: {c}")
        if d["overall"].get("comment", "").strip():
            out.append(f"- overall: {d['overall']['comment'].strip()}")

    (HERE / "RESULTS.md").write_text("\n".join(out) + "\n")
    print(f"{n} submitted responses -> RESULTS.md")


if __name__ == "__main__":
    main(sys.argv[1])  # writes RESULTS.md; rename it if the input is not human responses
