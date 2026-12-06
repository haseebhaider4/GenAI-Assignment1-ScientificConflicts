"""Compare model outputs with the gold labels and build the results table.

conflict_type is checked automatically against the gold label. Whether the
conflicting claim is right and the 1-5 explanation score are manual judgements,
read from results/manual_scores.csv.

Usage:
    python src/evaluate.py [--model openai/gpt-oss-20b]
Writes results/results.csv and results/results_table.md.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from prompts import STRATEGIES

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="openai/gpt-oss-20b")
    args = parser.parse_args()
    out_dir = ROOT / "outputs" / args.model.replace("/", "_")

    manual = {}
    with open(ROOT / "results" / "manual_scores.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            manual[(row["pair_id"], row["strategy"])] = row

    rows = []
    for gold_file in sorted((ROOT / "gold").glob("*.json")):
        gold = json.loads(gold_file.read_text(encoding="utf-8"))
        for strategy in STRATEGIES:
            pred_file = out_dir / strategy / f"{gold['pair_id']}.json"
            if not pred_file.exists():
                continue
            pred = json.loads(pred_file.read_text(encoding="utf-8"))
            m = manual.get((gold["pair_id"], strategy), {})
            rows.append({
                "pair_id": gold["pair_id"],
                "strategy": strategy,
                "gold_type": gold["conflict_type"],
                "predicted_type": pred.get("conflict_type"),
                "type_correct": pred.get("conflict_type") == gold["conflict_type"],
                "claim_correct": m.get("claim_correct", "?"),
                "explanation_score": m.get("explanation_score", "?"),
            })

    results = ROOT / "results"
    with open(results / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "| Pair | Strategy | Gold type | Predicted type | Type ok | Claim ok | Expl. (1-5) |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda r: (r["pair_id"], list(STRATEGIES).index(r["strategy"]))):
        lines.append(f"| {r['pair_id']} | {r['strategy']} | {r['gold_type']} | {r['predicted_type']} | "
                     f"{'yes' if r['type_correct'] else 'no'} | {r['claim_correct']} | {r['explanation_score']} |")

    summary = defaultdict(lambda: {"n": 0, "type": 0, "expl": 0.0})
    for r in rows:
        s = summary[r["strategy"]]
        s["n"] += 1
        s["type"] += r["type_correct"]
        s["expl"] += float(r["explanation_score"]) if r["explanation_score"] != "?" else 0
    lines += ["", "| Strategy | Type accuracy | Mean explanation score |", "|---|---|---|"]
    for name in STRATEGIES:
        if name in summary:
            s = summary[name]
            lines.append(f"| {name} | {s['type']}/{s['n']} | {s['expl'] / s['n']:.2f} |")

    (results / "results_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
