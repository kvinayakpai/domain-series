"""Fill a half-cleared cache (misses go to the gap list, the metric pins, or the planner's stored reply in /tmp/mp/plans2), then run all 313 twice from the cache.
python3 rerun_after_clearing.py fill | run N | compare"""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import plan_cache as C
R = Path(__file__).resolve().parents[1] / "results" / "benchmark-v2-plan-cache"
QS = json.load(open(Path(__file__).resolve().parents[1] / "questions-benchmark-v2.json")); ID = {q["question"]: q["id"] for q in QS}
def plan_fn(question):
    f = Path(__import__("os").environ.get("PLANS_DIR", "/tmp/mp/plans2")) / f"{ID[question]}.json"
    if not f.exists(): return None
    t = f.read_text().strip()
    if t.startswith("```"): t = t.strip("`").split("\n", 1)[1].rsplit("```", 1)[0]
    try: return json.loads(t)
    except Exception: return None
cmd = sys.argv[1]
if cmd == "fill":
    c = C.load(); src = collections.Counter()
    for q in QS:
        r = C.answer(q["question"], plan_fn=plan_fn, cache=c)
        src[r["source"]] += 1
    C.save(c); print(dict(src), "entries:", len(c["entries"]))
elif cmd == "run":
    c = C.load(); rows = []
    for q in QS:
        r = C.answer(q["question"], cache=c)
        rows.append(dict(id=q["id"], question=q["question"], source=r["source"], decision=r["decision"], layer=r["layer"], fingerprint=C.fingerprint(r["reply"]), reply=r["reply"]))
    json.dump(rows, open(R / f"{__import__("os").environ.get("RUN_PREFIX","after-clearing-run")}-{sys.argv[2]}.json", "w"), indent=1, ensure_ascii=False); print(sys.argv[2], len(rows), "from cache:", sum(x["source"] == "cache" for x in rows))
elif cmd == "compare":
    base = {x["id"]: x for x in json.load(open(R / "baseline-before-clearing.json"))}
    r1 = json.load(open(R / "after-clearing-run-1.json")); r2 = json.load(open(R / "after-clearing-run-2.json"))
    print("run 1 vs run 2 identical:", all(a["fingerprint"] == b["fingerprint"] for a, b in zip(r1, r2)))
    cleared = set(json.load(open(R / "cleared-half.json"))["cleared"]); kept = [x for x in r1 if C.key_of(x["question"]) not in cleared]; cl = [x for x in r1 if C.key_of(x["question"]) in cleared]
    same = lambda xs: sum(x["fingerprint"] == base[x["id"]]["fingerprint"] for x in xs)
    dec = lambda xs: sum(x["decision"] == base[x["id"]]["decision"] for x in xs)
    print("kept half:", len(kept), "same reply as before:", same(kept), "| cleared half:", len(cl), "same reply:", same(cl), "same decision:", dec(cl))
    flips = [(x["id"], base[x["id"]]["decision"], x["decision"]) for x in cl if x["decision"] != base[x["id"]]["decision"]]
    print("decision flips among cleared:", len(flips), flips)
    print("sources:", dict(collections.Counter(x["source"] for x in r1)))
