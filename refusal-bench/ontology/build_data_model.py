"""Derive the Store 014 data model from the data itself: tables, columns, keys and relationships (with cardinality and orphans).
python3 build_data_model.py OUTDIR   -> data-model.json (everything the other files are written from)"""
import itertools, json, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import planner as P, resolver as R

O = R.onto(); db = P.planner_db(); stems = list(O.tables)
q = lambda s: '"' + s + '"'
# which columns belong to the same join group (declared in the ontology spec)
line = next(l for l in P.schema_text().splitlines() if "can be joined" in l)
GROUP = {}
for item in line.split(": ", 1)[1].split("; "):
    g, cols = item.split(": "); [GROUP.__setitem__(c.strip(), g) for c in cols.split(",")]
AREA = {"customer-complaints-june": "payments", "pos-payments-june": "payments", "psp-upi-report-june": "payments", "upi-refunds-june": "payments", "upi-settlements-june": "payments",
        "pallets-june": "warehouse", "dc-pick-confirmations-june": "warehouse", "shipments-june": "warehouse", "shipping-notice-lines-june": "warehouse", "dc-stock-adjustments-june": "warehouse"}
area = lambda s: AREA.get(s, "store")
SHORT = {"dc-pick-confirmations-june": "pick_confirmations", "dc-stock-adjustments-june": "dc_stock_adjustments", "pos-lines-may-june": "pos_lines"}
short = lambda s: SHORT.get(s) or re.sub(r"-june$", "", s).replace("-", "_")

def cols_of(t): return [r[1] for r in db.execute(f"pragma table_info({q(t)})")]
rows_of = lambda t: db.execute(f"select count(*) from {q(t)}").fetchone()[0]

tables = {}
for t in stems:
    spec = O.tables[t]; n = rows_of(t); cols = {}
    for c in cols_of(t):
        cs = spec["cols"][c]
        nn, nd, mn, mx = db.execute(f"select count({q(c)}), count(distinct {q(c)}), min({q(c)}), max({q(c)}) from {q(t)}").fetchone()
        d = dict(kind=cs["kind"], unit=cs.get("unit"), additive=cs.get("additive") if cs["kind"] == "number" else None, nulls=n - nn, distinct=nd, min=mn, max=mx, group=GROUP.get(c), empty=(nn == 0))
        if cs["kind"] == "code" and nd <= 14: d["values"] = [r[0] for r in db.execute(f"select {q(c)}, count(*) c from {q(t)} where {q(c)} is not null group by 1 order by c desc")]
        if cs["kind"] == "time": d["date_only"] = bool(mx) and len(str(mx)) == 10
        cols[c] = d
    tables[t] = dict(short=short(t), area=area(t), label=spec["label"], grain=spec["grain"], role=spec["kind"], rows=n, covers=[spec.get("start"), spec.get("end")], date_column=spec["date"], columns=cols)

# primary / unique keys: the smallest column sets with no nulls whose values never repeat
for t, T in tables.items():
    n = T["rows"]; cand = [c for c, d in T["columns"].items() if d["nulls"] == 0 and d["kind"] in ("id", "code", "time", "text")]
    keys = []
    for size in (1, 2, 3):
        for combo in itertools.combinations(cand, size):
            if any(set(k) <= set(combo) for k in keys): continue
            if db.execute(f"select count(*) from (select distinct {', '.join(q(c) for c in combo)} from {q(t)})").fetchone()[0] == n: keys.append(combo)
        if keys and size >= 2: break
    T["keys"] = [list(k) for k in keys]

# relationships between tables
def tuples(t, cs): return f"select distinct {', '.join(q(c) for c in cs)} from {q(t)} where " + " and ".join(f"{q(c)} is not null" for c in cs)
def test(child, ccols, parent, pcols):
    ch = db.execute(f"select count(*) from ({tuples(child, ccols)})").fetchone()[0]
    if ch == 0: return None
    inc = db.execute(f"select count(*) from ({tuples(child, ccols)}) c where exists (select 1 from {q(parent)} p where " + " and ".join(f"p.{q(b)} = c.{q(a)}" for a, b in zip(ccols, pcols)) + ")").fetchone()[0]
    prow = db.execute(f"select count(*) from {q(parent)} where " + " and ".join(f"{q(b)} is not null" for b in pcols)).fetchone()[0]
    pdis = db.execute(f"select count(*) from ({tuples(parent, pcols)})").fetchone()[0]
    crow = db.execute(f"select count(*) from {q(child)} where " + " and ".join(f"{q(a)} is not null" for a in ccols)).fetchone()[0]
    orph_rows = db.execute(f"select count(*) from {q(child)} c where " + " and ".join(f"c.{q(a)} is not null" for a in ccols) + f" and not exists (select 1 from {q(parent)} p where " + " and ".join(f"p.{q(b)} = c.{q(a)}" for a, b in zip(ccols, pcols)) + ")").fetchone()[0]
    return dict(child_tuples=ch, matched=inc, parent_unique=(prow == pdis), child_unique=(crow == ch), orphan_rows=orph_rows, child_rows=crow)

rels = []
for X, Y in itertools.permutations(stems, 2):          # X = child, Y = parent
    cx, cy = tables[X]["columns"], tables[Y]["columns"]
    pairs = [(a, b) for a in cx for b in cy if not cx[a]["empty"] and not cy[b]["empty"] and GROUP.get(a) and GROUP.get(a) == GROUP.get(b)]
    if not pairs: continue
    extras = [(a, a) for a in cx if a in cy and not GROUP.get(a) and cx[a]["kind"] == "id" and not cx[a]["empty"] and not cy[a]["empty"] and a != "line" or (a in cy and a == "line" and cx[a]["kind"] == "id")]
    found = []
    for size in (1, 2, 3):
        for combo in itertools.combinations(pairs + extras, size):
            if len({p[0] for p in combo}) < size or len({p[1] for p in combo}) < size: continue
            if not any(GROUP.get(a) for a, b in combo): continue
            if len({GROUP.get(a) for a, b in combo if GROUP.get(a)}) < sum(1 for a, b in combo if GROUP.get(a)): continue   # one pair per group
            r = test(X, [a for a, b in combo], Y, [b for a, b in combo])
            if not r: continue
            exact = r["parent_unique"] and r["orphan_rows"] == 0
            if exact and not any(set(f["cols"]) <= set(combo) for f in found if f["exact"]):
                found.append(dict(child=X, parent=Y, cols=list(combo), exact=True, **r))
            elif not exact and r["parent_unique"] and size == 1 and r["matched"] / r["child_tuples"] >= 0.5 and not any(f["exact"] and set(f["cols"]) <= set(combo) for f in found):
                found.append(dict(child=X, parent=Y, cols=list(combo), exact=False, **r))
    rels += found
# a non-key link: the same identifier in two tables, neither side unique (many to many)
shared = []
for X, Y in itertools.combinations(stems, 2):
    cx, cy = tables[X]["columns"], tables[Y]["columns"]
    for a in cx:
        for b in cy:
            if cx[a]["empty"] or cy[b]["empty"] or not GROUP.get(a) or GROUP.get(a) != GROUP.get(b): continue
            if any(r["cols"] == [[a, b]] or r["cols"] == [(a, b)] for r in rels if {r["child"], r["parent"]} == {X, Y}): continue
            if any({r["child"], r["parent"]} == {X, Y} and any(c == (a, b) or c == [a, b] for c in r["cols"]) for r in rels): continue
            r = test(X, [a], Y, [b]); r2 = test(Y, [b], X, [a])
            if r and r2 and not r["parent_unique"] and not r2["parent_unique"] and min(r["matched"] / r["child_tuples"], r2["matched"] / r2["child_tuples"]) >= 0.5:
                shared.append(dict(a_table=X, a_col=a, b_table=Y, b_col=b, group=GROUP[a], a_values=r["child_tuples"], b_values=r2["child_tuples"], common=r["matched"]))
for r in rels: r["cols"] = [list(c) for c in r["cols"]]
out = dict(tables=tables, relationships=rels, shared_identifiers=shared, groups=GROUP)
Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
json.dump(out, open(Path(sys.argv[1]) / "data-model.json", "w"), indent=1, default=str, ensure_ascii=False)
print(len(tables), "tables;", sum(len(t["columns"]) for t in tables.values()), "columns;", len(rels), "key relationships;", len(shared), "shared identifiers")
