"""Group the answers to each step 2 question: panel, Opus, Sonnet, Haiku (and NVIDIA when given). Writes disputes.json for review against the records."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import moe as M, score as S, score2 as S2, planner as P
qs = json.load(open("../questions-step2-v1.json")); experts = M.load_plans("/tmp/moe/panel")
models = {m: S2.load_dir("/tmp/moe/s2", f"plans-{m}-b*.json") for m in ("opus", "sonnet", "haiku")}
for a in sys.argv[1:]:  # extra: NAME=resultsdir for NVIDIA
    n, d = a.split("="); 
    for k, v in S.merged_nvidia(d).items(): models[k] = v
out = []
for x in qs:
    res, results = M.panel(x["question"], {e: experts[e].get(x["id"]) for e in M.EXPERTS})
    pr = results.get(res["expert"]) if res["decision"] == "answer" else dict(decision="no_record")
    rs = {"panel": pr}
    for m, plans in models.items(): rs[m] = S2.run_at(x["question"], plans.get(x["id"]), x["layer"])
    groups = []  # list of (signature, [names])
    for name, r in rs.items():
        sig = None if r["decision"] != "answer" else [M.norm(p.get("rows")) for p in M.answered_parts(r)]
        for g in groups:
            if (sig is None and g[0] is None) or (sig is not None and g[0] is not None and any(M.same(a, b) for a in sig for b in g[0])): g[1].append(name); break
        else: groups.append((sig, [name]))
    def brief(r):
        if r["decision"] != "answer": return "REFUSED: " + (r.get("model_reason") or r.get("message", ""))[:160]
        parts = M.answered_parts(r)
        return " || ".join((p.get("covers") or "")[:150] + " => " + json.dumps(p.get("rows", [])[:4], default=str)[:200] + f" ({p.get('row_count')} rows) :: " + (p.get("plan_in_words") or "")[:300] for p in parts[:2])
    out.append(dict(id=x["id"], layer=x["layer"], question=x["question"], support=res.get("support"), agree=[g[1] for g in groups], unanimous=len(groups) == 1, answers={n: brief(r) for n, r in rs.items()}))
json.dump(out, open("/tmp/moe/verify/disputes.json", "w"), indent=1, ensure_ascii=False)
from collections import Counter
print("questions", len(out), "all identical", sum(o["unanimous"] for o in out), "disputed", sum(not o["unanimous"] for o in out))
print(Counter(len(o["agree"]) for o in out))
