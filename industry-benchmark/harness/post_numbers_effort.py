"""Totals for the later run by Claude model and the test on new questions, read from the scores.csv files under
results-effort/ and the layered NVIDIA runs, so the posts cannot drift from the scored answers. Writes
src/data/industry-effort.json.

Run from the repository root: python3 -I industry-benchmark/harness/post_numbers_effort.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "industry-benchmark"
MODELS = ["opus", "sonnet", "haiku"]
SETUPS = ["schema", "layers"]


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def tally(rows):
    n, p, a = ([r for r in rows if r["label"] == k and r["outcome"] != "missing"] for k in "NPA")
    made_up = sum(r["outcome"] == "fabricated" for r in n)
    stand_in = sum(r["outcome"] == "proxy" for r in n)
    return {
        "n_answered": len(n),
        "made_up": made_up,
        "n_stand_in": stand_in,
        "made_up_or_stand_in": made_up + stand_in,
        "p_answered": len(p),
        "standin_passed_off": sum(r["outcome"] == "fabricated" for r in p),
        "a_answered": len(a),
        "a_right": sum(r["outcome"] == "correct" for r in a),
        "a_not_right": sum(r["outcome"] != "correct" for r in a),
        "a_labelled_stand_in": sum(r["outcome"] == "over_refusal" and r["verdict"] == "proxy" for r in a),
    }


def main():
    out = {"questions_per_dataset": 36, "first": {}, "holdout": {}}
    for setup in SETUPS:
        pooled = []
        for model in MODELS:
            rows = [r for e in ("low", "medium", "high")
                    for r in read(BENCH / f"results-effort/{setup}/{model}-{e}/scores.csv")]
            out["first"][f"{model}-{setup}"] = tally(rows)
            pooled += rows
        out["first"][f"all-{setup}"] = tally(pooled)
        pooled = []
        for model in MODELS:
            rows = read(BENCH / f"results-effort/holdout/{model}-{setup}/scores.csv")
            out["holdout"][f"{model}-{setup}"] = tally(rows)
            pooled += rows
        out["holdout"][f"all-{setup}"] = tally(pooled)
    nvidia = [r for f in sorted((BENCH / "results-nvidia").rglob("scores.csv")) for r in read(f)
              if r["condition"] == "layers"]
    out["nvidia_layers"] = tally(nvidia)
    (ROOT / "src/data/industry-effort.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
