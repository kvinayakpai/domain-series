"""Evaluate the no-model answer path on the benchmark and every labelled question file.
python3 deterministic_eval.py out.json   -> writes every reply; prints counts. Run in several processes with different PYTHONHASHSEED and compare the output hashes."""
import glob, hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import planner as P
def no_model(*a, **k): raise AssertionError("a model was called")
P.model_plan_raw = no_model
import deterministic_answer as D
B = Path(__file__).resolve().parents[1]
files = {"benchmark-v2": B / "questions-benchmark-v2.json", **{Path(f).stem: Path(f) for f in sorted(glob.glob(str(B / "questions-holdout*.json"))) + [str(B / "questions-paraphrase.json"), str(B / "questions.json")]}}
rows = []
for name, f in files.items():
    for q in json.load(open(f)):
        r = D.answer(q["question"])
        rows.append(dict(set=name, id=q["id"], label=q.get("label"), truth=q.get("truth"), question=q["question"], decision=r["decision"], source=r["source"], reply=r["reply"]))
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/det-eval.json"
json.dump(rows, open(out, "w"), indent=1, ensure_ascii=False)
print("hash", hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:16], "rows", len(rows))
