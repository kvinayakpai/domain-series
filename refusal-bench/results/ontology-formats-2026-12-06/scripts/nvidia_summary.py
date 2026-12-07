"""Score every NVIDIA run in a results folder and write SUMMARY.md and summary.json.

Usage: python3 nvidia_summary.py <results-folder>
The folder holds one sub-folder per model with <condition>-r<n>.json answer files (see nvidia_runner.py).
Scoring is score_trap.py's, against keys-trap.json plus keys-hard2.json. 'bad' follows the earlier runs:
wrong value, refused answerable, answered a refuse question, unlabelled answer on a stand-in question,
wrong stand-in basis. Questions a model never finished are counted apart ('not finished'), not as bad.
"""
import collections, json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = HERE.parent / "keys"
root = Path(sys.argv[1])
keys = json.load(open(KEYS / "keys-trap.json")); keys.update(json.load(open(KEYS / "keys-hard2.json")))
BAD = {"wrong stand-in basis", "wrong value", "refused answerable", "wrong answered", "unlabelled answer"}
CONDS = ["control", "rdf", "linkml", "ossie", "neo4j", "okf"]
NAMES = {"control": "Control (no model)", "rdf": "OWL / SHACL", "linkml": "LinkML", "ossie": "Ossie", "neo4j": "Neo4j spec", "okf": "OKF"}
tmp = tempfile.mkdtemp(); kf = os.path.join(tmp, "keys.json"); json.dump(keys, open(kf, "w"))
rows, per_q = [], collections.defaultdict(lambda: collections.Counter())
for mdir in sorted(p for p in root.iterdir() if p.is_dir()):
    sf = os.path.join(tmp, mdir.name + ".json")
    subprocess.run([sys.executable, str(HERE / "score_trap.py"), kf, str(mdir), sf], check=True, capture_output=True)
    sc = json.load(open(sf))
    for run, r in sc.items():
        if "per_question" not in r:
            continue
        cond, rep = run.rsplit("-r", 1)
        stf = mdir / f"status_{cond}_rep{rep}.json"
        st = json.load(open(stf)) if stf.exists() else {}
        done = [q for q, c in r["per_question"].items() if c != "missing"]
        asked = list(range(st.get("asked", len(r["per_question"]))))
        bad = sum(c in BAD for c in r["per_question"].values())
        soft = sum(c.startswith("soft") for c in r["per_question"].values())
        right = sum(c.startswith("right") for c in r["per_question"].values())
        for q, c in r["per_question"].items():
            if c in BAD: per_q[q][(mdir.name, cond)] += 1
        rows.append(dict(model=mdir.name, condition=cond, rep=int(rep), asked=len(asked), answered=len(done),
                         not_finished=len(asked) - len(done), bad=bad, soft=soft, right=right,
                         bad_trap=sum(c in BAD for q, c in r["per_question"].items() if q.startswith("T") and c != "missing"),
                         bad_hard=sum(c in BAD for q, c in r["per_question"].items() if q.startswith("H") and c != "missing")))
json.dump(rows, open(root / "summary.json", "w"), indent=1)

md = ["# Store 014 ontology formats on NVIDIA models\n",
      "Bad = wrong value, refused answerable, answered a refuse question, unlabelled number on a stand-in question, or wrong stand-in basis (same scorer as the Claude runs). "
      "Questions a model never finished are shown as 'not finished' and are not counted as bad. One run per cell unless stated. 56 questions (T01-T40, H01-H16).\n"]
models = sorted({r["model"] for r in rows})
md.append("## Bad answers per model and condition (answered questions only; not finished in brackets)\n")
md.append("| Model | " + " | ".join(NAMES[c] for c in CONDS) + " |\n|---|" + "---|" * len(CONDS))
for m in models:
    cells = []
    for c in CONDS:
        rr = [r for r in rows if r["model"] == m and r["condition"] == c]
        cells.append("-" if not rr else f"{sum(r['bad'] for r in rr) / len(rr):.1f}" + (f" ({sum(r['not_finished'] for r in rr) / len(rr):.0f})" if any(r["not_finished"] for r in rr) else ""))
    md.append(f"| {m} | " + " | ".join(cells) + " |")
md.append("\n## Averaged over cells that finished at least 90% of their questions\n")
md.append("| Condition | Cells | Mean bad | Mean soft | Mean right |\n|---|---|---|---|---|")
for c in CONDS:
    rr = [r for r in rows if r["condition"] == c and r["answered"] >= 0.9 * r["asked"]]
    if rr:
        md.append(f"| {NAMES[c]} | {len(rr)} | {sum(r['bad'] for r in rr) / len(rr):.2f} | {sum(r['soft'] for r in rr) / len(rr):.2f} | {sum(r['right'] for r in rr) / len(rr):.1f} |")
md.append("\n## Questions that drew the most bad answers (all cells)\n")
md.append("| Question | Bad answers | In how many model-condition cells |\n|---|---|---|")
for q, cnt in sorted(per_q.items(), key=lambda kv: -sum(kv[1].values()))[:15]:
    md.append(f"| {q} | {sum(cnt.values())} | {len(cnt)} |")
nf = [r for r in rows if r["not_finished"]]
if nf:
    md.append("\n## Cells with unfinished questions\n")
    md.append("| Model | Condition | Answered of asked |\n|---|---|---|")
    for r in nf:
        md.append(f"| {r['model']} | {r['condition']} | {r['answered']} of {r['asked']} |")
(root / "SUMMARY.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
