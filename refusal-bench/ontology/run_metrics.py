import sys, json, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import semantic as S
from metrics_def import M
# The value shown for each metric: no settings (all products, all the dates the records hold). A metric that needs a value from the
# question (a threshold, a rate) has no value of its own.
for x in M:
    if any(k == "number" for k in (x.get("settings") or {}).values()):
        x["value"] = "set by the question: " + ", ".join(n.replace("_", " ") for n, k in sorted(x["settings"].items()) if k == "number"); continue
    try:
        r = S.run(x)
        if x["agg"] == "median": x["value"] = dict(zip(r["columns"], r["rows"][0]))
        elif x["agg"] == "table" or len(r["rows"]) > 1 or len(r["columns"]) > 1: x["value"] = dict(columns=r["columns"], rows=r["rows"])
        else: x["value"] = r["rows"][0][0]
    except Exception as e: x["value"] = f"ERROR {e}"
json.dump(M, open(sys.argv[1], "w"), indent=1, default=str)
for x in M: print(x["id"], "=>", json.dumps(x["value"], default=str)[:230])
