"""Build the user study's cases from the benchmark results.

    python3 app/user_study/build_items.py

Reads the benchmark cases and three systems' results (first repeat) and writes
app/frontend/public/user-study/items.json, copying the customer photos beside it.
The frontend serves both as static files, so the study page needs no API to load.

A case is included when at least two systems produced a write-up for it and its
photo, if any, is in git: photos kept out of git (third-party catalog images, a
teammate's upload) are not published on a public page. No labels or system names
go into the file's write-ups; the page shows them only as "Response A" and "B".
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BENCH = REPO / "docs" / "study_materials" / "benchmark"
OUT = REPO / "app" / "frontend" / "public" / "user-study"

# Study system -> benchmark results file. The two pipelines ran on the same code
# (`make benchmark VARIANT=model ARGS="--name ..."`); see app/user_study/README.md.
SYSTEMS = {
    "qwen": "model_current",
    "gpt_oss": "model_gpt_oss_120b",
    "single": "single_prompt",
}

ACTIONS = {"approve": "Approve", "deny": "Deny", "escalate": "Send to a person"}
REASONS = {
    "damaged": "Arrived damaged",
    "defective": "Defective / stopped working",
    "wrong_item": "Wrong item sent",
    "not_as_described": "Not as described",
    "changed_mind": "Changed my mind",
}
# Write-ups were stored cut at this many characters.
STORED_LIMIT = 400


def whole_sentences(text: str) -> str:
    """A write-up stored at the length limit, cut back to its last full sentence."""
    text = text.strip()
    if len(text) < STORED_LIMIT - 5:
        return text
    end = max(text.rfind(". "), text.rfind(".\n"), text.rfind("."))
    return text[: end + 1] if end > 0 else text


def write_up(row: dict) -> dict | None:
    """Action, photo assessment and reasoning, as a reviewer would read them; None
    when the system never reached a recommendation (e.g. sent back to the customer
    before any model ran, or a pipeline error)."""
    steps = row.get("steps") or {}
    rec = steps.get("recommendation") or {}
    if row.get("error") or rec.get("proposal") not in ACTIONS or not rec.get("note"):
        return None
    image = steps.get("image") or {}
    photo = image.get("note") if image.get("check") not in (None, "not_needed") else None
    return {
        "action": ACTIONS[rec["proposal"]],
        "photo": whole_sentences(photo) if photo else None,
        "reasoning": whole_sentences(rec["note"]),
    }


def tracked_photos() -> set[str]:
    out = subprocess.run(
        ["git", "ls-files", str(BENCH / "photos")],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return {Path(p).name for p in out.split()}


def main() -> int:
    spec = json.loads((BENCH / "cases.json").read_text())
    products = {
        p["sku"]: p for p in json.loads((REPO / "app" / "seed" / "products.json").read_text())
    }
    results: dict[str, dict[str, dict]] = {}
    for system, name in SYSTEMS.items():
        path = BENCH / "results" / f"{name}.jsonl"
        if not path.exists():
            print(f"missing {path.relative_to(REPO)}: run that benchmark first", file=sys.stderr)
            return 1
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        results[system] = {r["case"]: r for r in rows if r.get("repeat", 1) == 1}

    published = tracked_photos()
    items, skipped = [], []
    for case in spec["cases"]:
        ret, history = case["return"], case["history"]
        if ret["photo"] and ret["photo"] not in published:
            skipped.append(f"{case['key']} (photo not in git)")
            continue
        responses = {
            system: w
            for system, rows in results.items()
            if case["key"] in rows and (w := write_up(rows[case["key"]]))
        }
        if len(responses) < 2:
            skipped.append(f"{case['key']} ({len(responses)} write-up)")
            continue
        product = products[ret["sku"]]
        items.append(
            {
                "id": case["key"],
                "facts": {
                    "product": product["name"],
                    "price": product["price_cents"] / 100,
                    "reason": REASONS[ret["reason"]],
                    "note": ret["note"],
                    "days": ret["delivered_days_ago"],
                    "account_days": case["account_age_days"],
                    "orders": history["orders"],
                    "returns": history["approved_returns"] + history["denied_returns"],
                    "recent": history["recent_returns"],
                },
                "photo": f"photos/{ret['photo']}" if ret["photo"] else None,
                "responses": responses,
            }
        )

    (OUT / "photos").mkdir(parents=True, exist_ok=True)
    for item in items:
        if item["photo"]:
            name = Path(item["photo"]).name
            shutil.copyfile(BENCH / "photos" / name, OUT / "photos" / name)
    (OUT / "items.json").write_text(json.dumps({"items": items}, indent=1) + "\n")

    pairs = sum(len(i["responses"]) * (len(i["responses"]) - 1) // 2 for i in items)
    print(f"{len(items)} cases, {pairs} possible pairs -> {OUT.relative_to(REPO)}/items.json")
    for s in skipped:
        print(f"  skipped {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
