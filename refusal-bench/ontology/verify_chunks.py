"""Build anonymised review chunks for independent verifiers from the step 2 answers (panel + Claude models, and NVIDIA when given)."""
import json, random, sqlite3, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import moe as M, score as S, score2 as S2, planner as P
random.seed(14)
V = Path("/tmp/moe/verify"); V.mkdir(exist_ok=True)
src = P.planner_db(); src.commit(); db = sqlite3.connect(V / "store014.sqlite"); src.backup(db); db.close()
qs = json.load(open("../questions-step2-v1.json")); experts = M.load_plans("/tmp/moe/panel")
models = {m: S2.load_dir("/tmp/moe/s2", f"plans-{m}-b*.json") for m in ("opus", "sonnet", "haiku")}
items, key = [], {}
def show(r):
    if r["decision"] != "answer": return "REFUSED: " + (r.get("model_reason") or r.get("message", ""))[:200]
    out = []
    for p in M.answered_parts(r)[:3]:
        out.append("covers: " + (p.get("covers") or "-")[:220] + "\n   plan: " + (p.get("plan_in_words") or "")[:420] + "\n   result (" + str(p.get("row_count")) + " rows): " + json.dumps(p.get("rows", [])[:6], default=str)[:420])
    return "\n".join(out)
for x in qs:
    res, results = M.panel(x["question"], {e: experts[e].get(x["id"]) for e in M.EXPERTS})
    rs = {"panel": results.get(res["expert"]) if res["decision"] == "answer" else dict(decision="no_record")}
    for m, plans in models.items(): rs[m] = S2.run_at(x["question"], plans.get(x["id"]), x["layer"])
    groups = []
    for name, r in rs.items():
        sig = None if r["decision"] != "answer" else [M.norm(p.get("rows")) for p in M.answered_parts(r)]
        for g in groups:
            if (sig is None and g["sig"] is None) or (sig is not None and g["sig"] is not None and any(M.same(a, b) for a in sig for b in g["sig"])): g["names"].append(name); break
        else: groups.append(dict(sig=sig, names=[name], r=r))
    items.append(dict(id=x["id"], layer=x["layer"], question=x["question"], groups=groups))
disputed = [i for i in items if len(i["groups"]) > 1]
same = [i for i in items if len(i["groups"]) == 1]
random.shuffle(same)
sample = []
for L in ("schema", "ontology", "knowledge"):
    sample += [i for i in same if i["layer"] == L][:{"schema": 9, "ontology": 6, "knowledge": 9}[L]]
todo = disputed + sample
random.shuffle(todo)
K = 6; size = -(-len(todo) // K)
for k in range(K):
    chunk = todo[k * size:(k + 1) * size]; txt = []; kk = {}
    for i in chunk:
        gs = i["groups"][:]; random.shuffle(gs); letters = "ABCDEFGH"
        kk[i["id"]] = {letters[j]: dict(names=g["names"], sig=g["sig"]) for j, g in enumerate(gs)}
        txt.append(f"=== {i['id']} (layer assigned: {i['layer']})\nQUESTION: {i['question']}\n" + "\n".join(f"-- Answer {letters[j]}:\n   " + show(g["r"]) for j, g in enumerate(gs)))
    (V / f"review-{k+1}.txt").write_text("\n\n".join(txt)); json.dump(kk, open(V / f"key-{k+1}.json", "w"), default=str)
    print(k + 1, len(chunk), "questions")
print("disputed", len(disputed), "sampled unanimous", len(sample))
