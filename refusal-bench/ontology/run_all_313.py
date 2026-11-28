"""Run all benchmark v2 questions through the plan-cache process, twice in separate processes, and compare.
python3 run_all_313.py plan     # store plans for questions with none, from /tmp/mp/plans/<id>.json (the planning model's replies)
python3 run_all_313.py run N    # answer all questions from the cache only (no model); write ../results/benchmark-v2-plan-cache/run-N.json
python3 run_all_313.py compare  # compare the runs
"""
import json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import plan_cache as C
OUT = Path(__file__).resolve().parents[1] / "results" / "benchmark-v2-plan-cache"
QS = json.load(open(Path(__file__).resolve().parents[1] / "questions-benchmark-v2.json"))

def parse(txt):
    txt = txt.strip()
    if txt.startswith("```"): txt = txt.strip("`").split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(txt)

cmd = sys.argv[1]
if cmd == "plan":
    c = C.load(); added = []; bad = []
    for q in QS:
        if C.key_of(q["question"]) in c["entries"]: continue
        f = Path("/tmp/mp/plans") / f"{q['id']}.json"
        if not f.exists(): bad.append((q["id"], "no plan file")); continue
        try: plan = parse(f.read_text())
        except Exception as ex: bad.append((q["id"], f"unreadable: {ex}")); continue
        e = C.put(c, q["question"], plan, status="checked", source="claude-agent:prompt_v4")
        (added if e else bad).append(q["id"] if e else (q["id"], "plan not usable"))
    C.save(c); print("added", len(added), "not stored", bad)
elif cmd == "gap":   # questions on the knowledge layer's list of 63 that were answered with partial evidence: refuse outright, from the knowledge layer's entry
    c = C.load(); g = json.load(open(Path(__file__).resolve().parents[1] / "knowledge-layer" / "gap-questions-in-benchmark.json")); qs = {q["id"]: q for q in QS}; n = 0
    for x in g:
        q = qs[x["benchmark_id"]]; e = c["entries"][C.key_of(q["question"])]
        if e["decision"] != "answer": continue
        old = e["plan"]; new = C.put(c, q["question"], {"gap": x["gap_n"]}, status="checked", source="knowledge-layer gap list")
        new["replaced_plan"] = old; n += 1
    C.save(c); print(n, "answered gap questions changed to outright refusals")
elif cmd == "run":
    n = sys.argv[2]; c = C.load(); rows = []
    for q in QS:
        r = C.answer(q["question"], cache=c)
        rows.append(dict(id=q["id"], question=q["question"], source=r["source"], decision=r["decision"], layer=r["layer"], status=r["status"], fingerprint=C.fingerprint(r["reply"]), reply=r["reply"]))
    OUT.mkdir(parents=True, exist_ok=True); json.dump(rows, open(OUT / f"run-{n}.json", "w"), indent=1, ensure_ascii=False)
    print(n, len(rows), "answered; from cache:", sum(r["source"] == "cache" for r in rows))
elif cmd == "compare":
    runs = [json.load(open(f)) for f in sorted(OUT.glob("run-*.json"))]
    base = runs[0]; diffs = [(a["id"]) for i, a in enumerate(base) for r in runs[1:] if r[i]["fingerprint"] != a["fingerprint"]]
    print(len(runs), "runs;", len(base), "questions;", "identical in every run" if not diffs else f"{len(set(diffs))} differ: {sorted(set(diffs))[:10]}")
