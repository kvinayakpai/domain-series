import sys, json, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import planner as P, resolver as R
from metrics_def import M
O = R.onto(); db = P.planner_db()
SHORT = json.load(open("/tmp/moe/dm/data-model.json"))["tables"]
for stem, T in SHORT.items():
    db.execute(f'create view if not exists "{T["short"]}" as select * from "{stem}"')
for x in M:
    try:
        cur = db.execute(x["sql"]); rows = cur.fetchall(); names = [c[0] for c in cur.description]
        if x["agg"] == "median":
            v = [r[0] for r in rows if r[0] is not None]; x["value"] = dict(median=round(statistics.median(v),2), max=round(max(v),2), n=len(v))
        elif x["agg"] == "table" or len(rows) > 1 or len(names) > 1: x["value"] = dict(columns=names, rows=[list(r) for r in rows])
        else: x["value"] = rows[0][0]
    except Exception as e: x["value"] = f"ERROR {e}"
json.dump(M, open(sys.argv[1], "w"), indent=1, default=str)
for x in M: print(x["id"], "=>", json.dumps(x["value"], default=str)[:230])
