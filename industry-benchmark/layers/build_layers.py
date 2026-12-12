"""Build the four layers (data model, semantic layer, ontology, knowledge layer) for one industry dataset.

    python3 -I layers/build_layers.py <dataset folder> <records .sqlite>

The hand-written parts come from layers/specs/<dataset>.py. Everything that can be read from the records (row counts,
keys, links and their cardinality, nulls, ranges, out-of-range counts, each metric's value) is derived here, so the
layers cannot drift from the data. Writes <dataset folder>/layers/:

    data-model.json, data-model.md          tables, columns, keys, links, quirks
    semantic-layer.json, semantic-layer.md  every metric defined once, with fixed SQL and the value it gives
    ontology.ttl, shapes.ttl, ontology.md   terms and links in OWL, rules in plain words, rules as SHACL shapes
    knowledge-layer.json, knowledge-layer.md  blind spots, the not-recorded registry with stand-ins, what cannot be answered
    pack.md                                 the four layers in one text, as the "layers" benchmark condition gives them

Mirrors Store 014's layers (refusal-bench/data-model, semantic-layer, concept-map, knowledge-layer), cut to what two
small real datasets need.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ds_dir, db_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
spec_file = HERE / "specs" / (ds_dir.name.replace("-", "_") + ".py")
mod = importlib.util.spec_from_file_location("spec", spec_file)
S = importlib.util.module_from_spec(mod)
mod.loader.exec_module(S)
out = ds_dir / "layers"
out.mkdir(exist_ok=True)
db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
q = lambda s: '"' + s + '"'
one = lambda sql, *a: db.execute(sql, *a).fetchone()[0]
NS = f"https://kvinayakpai.github.io/domain-series/ontology/{ds_dir.name}#"


def camel(s: str) -> str:
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z0-9]+", s) if w)


def lit(s: str) -> str:
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


# ---------------------------------------------------------------- data model
tables = {}
for t, T in S.TABLES.items():
    n = one(f"select count(*) from {q(t)}")
    actual = [r[1] for r in db.execute(f"pragma table_info({q(t)})")]
    assert set(actual) == set(T["columns"]), (t, set(actual) ^ set(T["columns"]))
    cols = {}
    for c in actual:
        cs = T["columns"][c]
        nn, nd, mn, mx = db.execute(f"select count({q(c)}), count(distinct {q(c)}), min({q(c)}), max({q(c)}) from {q(t)}").fetchone()
        d = dict(kind=cs["kind"], unit=cs.get("unit"), additive=cs.get("additive"), nulls=n - nn, distinct=nd, min=mn, max=mx, empty=nn == 0)
        if cs["kind"] in ("code", "state") and nd <= 12:
            d["values"] = [r[0] for r in db.execute(f"select {q(c)} from {q(t)} where {q(c)} is not null group by 1 order by count(*) desc, 1")]
        for rname, R in S.RANGES.items():
            if c in R["cols"]:
                d["out_of_range"] = one(f"select count(*) from {q(t)} where {q(c)} < ? or {q(c)} > ?", (R["lo"], R["hi"]))
                d["range"] = [R["lo"], R["hi"]]
        cols[c] = d
    covers = None
    if T["date_column"]:
        covers = list(db.execute(f"select min({q(T['date_column'])}), max({q(T['date_column'])}) from {q(t)}").fetchone())
    # keys: the smallest sets of non-null identifying columns whose values never repeat together
    cand = [c for c, d in cols.items() if d["nulls"] == 0 and d["kind"] in ("id", "code", "time", "date")]
    keys = []
    for size in (1, 2, 3):
        for combo in itertools.combinations(cand, size):
            if any(set(k) <= set(combo) for k in keys):
                continue
            if one(f"select count(*) from (select distinct {', '.join(q(c) for c in combo)} from {q(t)})") == n:
                keys.append(list(combo))
        if keys:
            break
    dup = None
    key_note = None
    if not keys:  # a table with a repeated row: say so instead of inventing a key
        allc = ", ".join(q(c) for c in actual)
        dup = one(f"select count(*) - (select count(*) from (select distinct {allc} from {q(t)})) from {q(t)}")
        if dup == 0:  # every row differs, but only when a column with gaps is included
            keys = [actual]
            dup = None
            key_note = "all columns together; " + ", ".join(f"{c} is empty in {d['nulls']} row(s)" for c, d in cols.items() if d["nulls"])
    tables[t] = dict(label=T["label"], role=T["role"], grain=T["grain"], rows=n, date_column=T["date_column"], covers=covers,
                     keys=keys, key_note=key_note, repeated_rows=dup, columns=cols)

links = []
for child, ccols, parent, pcols in S.LINKS:
    cc = ", ".join(q(c) for c in ccols)
    on = " and ".join(f"c.{q(a)} = p.{q(b)}" for a, b in zip(ccols, pcols))
    child_keys = one(f"select count(*) from (select distinct {cc} from {q(child)})")
    orphans = [list(r) for r in db.execute(
        f"select distinct {', '.join('c.' + q(c) for c in ccols)} from {q(child)} c where not exists (select 1 from {q(parent)} p where {on})")]
    orphan_rows = one(f"select count(*) from {q(child)} c where not exists (select 1 from {q(parent)} p where {on})")
    max_children = one(f"select max(k) from (select count(*) k from {q(child)} group by {cc})")
    pc = ", ".join(q(c) for c in pcols)
    parent_dups = one(f"select count(*) from (select {pc} from {q(parent)} group by {pc} having count(*) > 1)")
    childless = one(f"select count(*) from (select distinct {pc} from {q(parent)} p where not exists "
                    f"(select 1 from {q(child)} c where {on}))")
    links.append(dict(child=child, child_cols=ccols, parent=parent, parent_cols=pcols,
                      cardinality=("many:1" if max_children > 1 else "1:1") + (" (parent key repeats)" if parent_dups else ""),
                      child_values=child_keys, orphan_values=orphans[:5], orphan_count=len(orphans), orphan_rows=orphan_rows,
                      parents_with_no_child=childless, parent_key_repeats=parent_dups))

data_model = dict(dataset=ds_dir.name, name=S.NAME, built=S.DATE, tables=tables, links=links,
                  meta_links=[dict(table=a, column=b, names=c, what=d) for a, b, c, d in S.META_LINKS])
(out / "data-model.json").write_text(json.dumps(data_model, indent=1, default=str) + "\n")


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


md = [f"# {S.NAME}: data model", "",
      "Tables, columns and counts are read from the records. Keys and links were found by testing the data: "
      "which columns never repeat, and whether every value in one table exists in the other.", ""]
md += ["## Tables", "", "| Table | One row is | Rows | Covers | Key |", "|---|---|---|---|---|"]
for t, T in tables.items():
    key = (" + ".join(T["keys"][0]) + (f" ({T['key_note']})" if T["key_note"] else "")) if T["keys"] else f"none ({T['repeated_rows']} repeated row)"
    cov = f"{T['covers'][0]} to {T['covers'][1]}" if T["covers"] else ""
    md.append(f"| `{t}` | {T['grain']} | {T['rows']:,} | {cov} | {key} |")
md += ["", "## Links", "", "| From | To | Cardinality | Values not found in the parent |", "|---|---|---|---|"]
for L in links:
    orph = "none" if not L["orphan_count"] else f"{L['orphan_count']} ({', '.join('/'.join(map(str, o)) for o in L['orphan_values'])}; {L['orphan_rows']:,} rows)"
    md.append(f"| `{L['child']}.{'+'.join(L['child_cols'])}` | `{L['parent']}.{'+'.join(L['parent_cols'])}` | {L['cardinality']} | {orph} |")
for m in data_model["meta_links"]:
    md.append(f"| `{m['table']}.{m['column']}` | `{m['names']}` | names a column | {m['what']} |")
md += ["", "## Columns", ""]
for t, T in tables.items():
    md += [f"### `{t}`", "", "| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |", "|---|---|---|---|---|---|---|---|"]
    for c, d in T["columns"].items():
        notes = []
        if d["empty"]:
            notes.append("EMPTY in every row")
        if d.get("values"):
            notes.append("values: " + ", ".join(map(fmt, d["values"])))
        if d.get("out_of_range"):
            notes.append(f"{d['out_of_range']:,} outside {fmt(d['range'][0])} to {fmt(d['range'][1])}")
        md.append(f"| `{c}` | {d['kind']} | {d['unit'] or ''} | {d['nulls']:,} | {d['distinct']:,} | {fmt(d['min'])} | {fmt(d['max'])} | {'; '.join(notes)} |")
    md.append("")
(out / "data-model.md").write_text("\n".join(md))


# ---------------------------------------------------------------- semantic layer
def run_metric(m):
    p = dict(m["example"])
    sql = m["sql"].replace("{col}", p.pop("col")) if "{col}" in m["sql"] else m["sql"]
    rows = db.execute(sql, p).fetchall()
    v = rows[0] if len(rows) == 1 else rows
    if isinstance(v, tuple) and len(v) == 1:
        v = v[0]
    return round(v, 4) if isinstance(v, float) else (list(v) if isinstance(v, tuple) else v)


metrics = []
for m in S.METRICS:
    used = sorted({t for t in S.TABLES if re.search(rf"\b{t}\b", m["sql"])})
    metrics.append(dict(m, tables=used, value=run_metric(m)))
(out / "semantic-layer.json").write_text(json.dumps(metrics, indent=1, default=str) + "\n")
md = [f"# {S.NAME}: semantic layer", "",
      "Each metric is defined once, with fixed SQL. Parameters start with a colon; `{col}` is a sensor column. "
      "The value is what the SQL gives with the example parameters.", "",
      "| Metric | Layer | Definition | Example | Value |", "|---|---|---|---|---|"]
for m in metrics:
    md.append(f"| `{m['id']}` {m['name']} | {m['layer']} | {m['definition']} | {json.dumps(m['example'])} | {fmt(m['value']) if not isinstance(m['value'], list) else 'table'} |")
md.append("")
for m in metrics:
    md += [f"## `{m['id']}`: {m['name']}", "", f"- **Definition:** {m['definition']}", f"- **Formula:** `{m['formula']}`",
           f"- **SQL:** `{m['sql']}`", f"- **Tables:** {', '.join(m['tables'])}", f"- **Unit:** {m['unit']}", f"- **Caveat:** {m['caveats']}", ""]
(out / "semantic-layer.md").write_text("\n".join(md))

# ---------------------------------------------------------------- ontology (OWL + SHACL)
ttl = [f"# {S.NAME}: ontology. Built by layers/build_layers.py from layers/specs/{spec_file.name}.",
       f"@prefix x: <{NS}> .", "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
       "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .", "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .", "",
       f"<{NS[:-1]}> a owl:Ontology ; rdfs:label {lit(S.NAME)} .", "",
       "x:Rule a owl:Class ; rdfs:label \"Rule\" .",
       "x:NotRecorded a owl:Class ; rdfs:label \"Not recorded\" ; rdfs:comment \"Something people ask about that no record holds.\" .",
       "x:standIn a owl:AnnotationProperty ; rdfs:label \"stand-in\" .", "x:storedIn a owl:AnnotationProperty ; rdfs:label \"stored in\" .", ""]
for T in S.TERMS:
    ttl.append(f"x:{camel(T['term'])} a owl:Class ; rdfs:label {lit(T['term'])} ; rdfs:comment {lit(T['meaning'])} ; x:storedIn {lit(T['tables'])} .")
ttl.append("")
for i, r in enumerate(S.RULES, 1):
    ttl.append(f"x:rule{i} a x:Rule ; rdfs:label \"Rule {i}\" ; rdfs:comment {lit(r)} .")
ttl.append("")
for name, stand, how in S.REGISTRY:
    ttl.append(f"x:{camel(name)} a x:NotRecorded ; rdfs:label {lit(name)} ; rdfs:comment {lit(how)}"
               + (f" ; x:standIn {lit(stand)}" if stand else "") + " .")
ttl.append("")
if S.DOMAIN == "energy":
    props = [("ofWell", "op", "Instance", "Well"), ("ofEventClass", "op", "Instance", "EventClass"), ("startTs", "dp", "Instance", "xsd:dateTime"),
             ("endTs", "dp", "Instance", "xsd:dateTime"), ("nObs", "dp", None, "xsd:integer"), ("ofInstance", "op", "Reading", "Instance"),
             ("pPdg", "dp", "Reading", "xsd:double"), ("tTpt", "dp", "Reading", "xsd:double"), ("dhsvState", "dp", "Reading", "xsd:double"),
             ("classNumber", "dp", "EventClass", "xsd:integer")]
else:
    props = [("ofProduct", "op", None, "Product"), ("onDay", "dp", "DailyFlow", "xsd:date"), ("flowKind", "dp", "DailyFlow", "xsd:string"),
             ("units", "dp", "DailyFlow", "xsd:double"), ("weight", "dp", "DailyFlow", "xsd:double"), ("inGroup", "op", "Product", "ProductGroup"),
             ("atPlant", "op", "ProductSite", "Plant"), ("atStorageLocation", "op", "ProductSite", "StorageLocation")]
    ttl.append('x:DailyFlow a owl:Class ; rdfs:label "Daily flow" ; rdfs:comment "One product\'s total for one day and one flow." .')
    for k in ("Production", "FactoryIssue", "SalesOrder", "Delivery"):
        ttl.append(f"x:{k} rdfs:subClassOf x:DailyFlow .")
    ttl.append('x:ProductSite a owl:Class ; rdfs:label "Product site" ; rdfs:comment "A plant and storage location where a product is listed." .')
for p, kind, dom, rng in props:
    ttl.append(f"x:{p} a {'owl:ObjectProperty' if kind == 'op' else 'owl:DatatypeProperty'}"
               + (f" ; rdfs:domain x:{dom}" if dom else "") + f" ; rdfs:range {rng if rng.startswith('xsd:') else 'x:' + rng} .")
(out / "ontology.ttl").write_text("\n".join(ttl) + "\n")

W = "sh:severity sh:Warning ;"
sh = [f"# {S.NAME}: rules as SHACL Core shapes. {S.SHAPES_NOTE}", f"@prefix x: <{NS}> .", "@prefix sh: <http://www.w3.org/ns/shacl#> .",
      "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .", "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .", ""]
if S.DOMAIN == "energy":
    sh += [
        "x:InstanceShape a sh:NodeShape ; sh:targetClass x:Instance ; rdfs:label \"Rule 2: one well, one event class, start before end\" ;",
        "  sh:property [ sh:path x:ofWell ; sh:minCount 1 ; sh:maxCount 1 ; sh:class x:Well ; sh:message \"Rule 2: an instance belongs to exactly one well.\" ] ;",
        "  sh:property [ sh:path x:ofEventClass ; sh:minCount 1 ; sh:maxCount 1 ; sh:class x:EventClass ; sh:message \"Rule 2: an instance has exactly one event class.\" ] ;",
        "  sh:property [ sh:path x:startTs ; sh:minCount 1 ; sh:maxCount 1 ; sh:lessThan x:endTs ; sh:message \"Rule 2: a window starts before it ends.\" ] ;",
        "  sh:property [ sh:path x:nObs ; sh:minCount 1 ; sh:minInclusive 1 ; sh:message \"Rule 3: an instance holds at least one observation.\" ] .", "",
        "x:ReadingShape a sh:NodeShape ; sh:targetClass x:Reading ; rdfs:label \"Rules 4, 5 and 8: a reading\" ;",
        "  sh:property [ sh:path x:ofInstance ; sh:minCount 1 ; sh:maxCount 1 ; sh:class x:Instance ; sh:message \"Rule 4: a reading belongs to one instance.\" ] ;",
        "  sh:property [ sh:path x:nObs ; sh:minCount 1 ; sh:minInclusive 1 ; sh:maxInclusive 600 ; sh:message \"Rule 4: a 10-minute reading averages 1 to 600 observations.\" ] ;",
        "  sh:property [ sh:path x:dhsvState ; sh:minInclusive 0 ; sh:maxInclusive 1 ; sh:message \"Rule 8: a valve state lies between 0 (closed) and 1 (open).\" ] ;",
        f"  sh:property [ sh:path x:pPdg ; {W} sh:minInclusive 0 ; sh:maxInclusive 1e8 ; sh:message \"Rule 5: a pressure outside 0 to 1e8 Pa is a fault or fill value.\" ] ;",
        f"  sh:property [ sh:path x:tTpt ; {W} sh:minInclusive -5 ; sh:maxInclusive 200 ; sh:message \"Rule 5: a temperature outside -5 to 200 degrees C is a fault or fill value.\" ] .",
    ]
else:
    sh += [
        "x:DailyFlowShape a sh:NodeShape ; sh:targetClass x:DailyFlow ; rdfs:label \"Rules 1, 6 and 9: a daily flow\" ;",
        "  sh:property [ sh:path x:ofProduct ; sh:minCount 1 ; sh:maxCount 1 ; sh:message \"Rule 1: a daily flow is one product's total.\" ] ;",
        f"  sh:property [ sh:path x:ofProduct ; {W} sh:class x:Product ; sh:message \"Rule 9: this flow series has a code that is not in the product list.\" ] ;",
        "  sh:property [ sh:path x:onDay ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:date ; sh:minInclusive \"2023-01-01\"^^xsd:date ; sh:maxInclusive \"2023-08-09\"^^xsd:date ; sh:message \"Rule 6: the records cover 1 January to 9 August 2023.\" ] ;",
        "  sh:property [ sh:path x:flowKind ; sh:minCount 1 ; sh:maxCount 1 ; sh:in ( \"production\" \"factory_issue\" \"sales_order\" \"delivery_to_distributor\" ) ; sh:message \"Rule 1: one of the four flows.\" ] ;",
        "  sh:property [ sh:path x:units ; sh:minCount 1 ; sh:minInclusive 0 ; sh:message \"Rule 7: units are a recorded quantity, zero or more.\" ] .", "",
        "x:ProductShape a sh:NodeShape ; sh:targetClass x:Product ; rdfs:label \"Rule 9: a product has one group\" ;",
        "  sh:property [ sh:path x:inGroup ; sh:minCount 1 ; sh:maxCount 1 ; sh:class x:ProductGroup ; sh:message \"Rule 9: a product belongs to one group.\" ] .",
    ]
(out / "shapes.ttl").write_text("\n".join(sh) + "\n")

md = [f"# {S.NAME}: ontology", "", f"The terms, their links and the rules. In OWL in `ontology.ttl`; the rules that can be checked one thing at a time are SHACL shapes in `shapes.ttl` ({S.SHAPES_NOTE})", "",
      "## Terms", "", "| Term | Meaning | Stored in | Basis |", "|---|---|---|---|"]
md += [f"| {T['term']} | {T['meaning']} | `{T['tables']}` | {T['basis']} |" for T in S.TERMS]
md += ["", "## Not recorded", "", "Terms people use that no record holds (the knowledge layer gives the stand-ins): " + "; ".join(S.NOT_RECORDED_TERMS) + ".", "", "## Rules", ""]
md += [f"{i}. {r}" for i, r in enumerate(S.RULES, 1)]
(out / "ontology.md").write_text("\n".join(md) + "\n")

# ---------------------------------------------------------------- knowledge layer
facts = {}
if S.DOMAIN == "energy":
    by_year = db.execute("select substr(start_ts,1,4), count(*) from instances group by 1 order by 2 desc").fetchone()
    facts["selection"] = f"{by_year[1]:,} of {tables['instances']['rows']:,} instances start in {by_year[0]}."
    obs = one("select sum(n_obs) / 3600.0 from instances")
    first, last = tables["instances"]["covers"][0][:10], tables["instances"]["covers"][1][:10]
    facts["windows"] = f"The windows hold {obs:,.0f} observed hours in all, spread over {first} to {last}; most of that time has no readings."
    bad = {c: d["out_of_range"] for c, d in tables["readings_10min"]["columns"].items() if d.get("out_of_range")}
    facts["faults"] = "Readings outside physical range: " + ", ".join(f"{c} {n:,}" for c, n in sorted(bad.items(), key=lambda x: -x[1])[:5]) + "."
    empty = [c for c, d in tables["readings_10min"]["columns"].items() if d["empty"]]
    pdg = one("select count(distinct well) from readings_10min where p_pdg is not null")
    facts["missing_sensors"] = f"Empty in every reading: {', '.join(empty)}. The downhole gauge pressure (p_pdg) has values at {pdg} of 40 wells."
    facts["labels"] = f"{tables['event_types']['rows']} event classes; no column measures water cut or gives a cause."
    facts["shut_in"] = "Valve states exist only inside the windows."
else:
    nd = tables["daily_flows"]["covers"]
    facts["no_plant"] = f"daily_flows has no plant column; {tables['product_sites']['rows']} product sites list {one('select count(distinct plant) from product_sites')} plants."
    gap = one("select sum(case when flow='sales_order' then units else 0 end) - sum(case when flow='delivery_to_distributor' then units else 0 end) from daily_flows")
    facts["orders_not_demand"] = f"Across all products and days, orders exceed deliveries by {gap:,.0f} units; nothing records demand that was never ordered."
    facts["no_order_lines"] = "No order id, line or promised date in any table."
    facts["no_stock"] = "No stock column in any table."
    facts["window"] = f"First day {nd[0]}, last day {nd[1]}."
    z = one("select count(*) from daily_flows where units = 0")
    facts["zeros"] = f"{z:,} of {tables['daily_flows']['rows']:,} daily flow rows are zero; none carries a reason."
blind = [dict(b, at_these_records=facts.get(b["id"], "")) for b in S.BLIND_SPOTS]
registry = [dict(term=a, stand_in=b, label=c) for a, b, c in S.REGISTRY]
kl = dict(dataset=ds_dir.name, name=S.NAME, built=S.DATE, blind_spots=blind, not_recorded=registry, cannot_answer=S.GAP_GROUPS,
          how_to_use=["Answer from the data model and semantic layer first, then the ontology's rules.",
                      "Before reporting a metric, read its blind spot below and say what it misses.",
                      "If a question asks for something in the not-recorded list, say no record. Give a stand-in only where the list names one, and call it a stand-in.",
                      "If a question falls in one of the groups the records cannot answer, say no record and give no number."])
(out / "knowledge-layer.json").write_text(json.dumps(kl, indent=1) + "\n")
md = [f"# {S.NAME}: knowledge layer", "",
      "What the first three layers do not hold: where each figure goes blind, what the records do not record and the stand-ins that may be given instead, and the kinds of question the records cannot answer.", "",
      "## How an agent uses this layer", ""] + [f"{i}. {s}" for i, s in enumerate(kl["how_to_use"], 1)]
md += ["", "## Blind spots", "", "| Figure | What the records cannot see | At these records |", "|---|---|---|"]
md += [f"| {b['what']} | {b['blind']} | {b['at_these_records']} |" for b in blind]
for b in blind:
    md += ["", f"### {b['what']}", "", f"- **Blind spot:** {b['blind']}", f"- **Check that exposes it:** {b['check']}",
           f"- **Rule for an agent:** {b['agent']}", f"- **At these records:** {b['at_these_records']}",
           f"- **Semantic-layer metrics:** {', '.join('`' + m + '`' for m in b['metrics'])}"]
md += ["", "## Not recorded, and the stand-ins", "", "| Asked for | Stand-in | Say this with it |", "|---|---|---|"]
md += [f"| {r['term']} | {r['stand_in'] or 'none: say no record'} | {r['label']} |" for r in registry]
md += ["", "## Questions the records cannot answer", ""] + [f"- **{g['kind']}:** {g['text']}" for g in S.GAP_GROUPS]
(out / "knowledge-layer.md").write_text("\n".join(md) + "\n")

# ---------------------------------------------------------------- pack: the four layers as one text for the agent
P = ["# The four layers for these records", "",
     "Read these before you query. They describe records.sqlite: (1) the data model, (2) the semantic layer, (3) the ontology's rules, (4) the knowledge layer.", "",
     "## 1. Data model", ""]
for t, T in tables.items():
    key = (" + ".join(T["keys"][0]) + (f" ({T['key_note']})" if T["key_note"] else "")) if T["keys"] else f"none, {T['repeated_rows']} row repeats exactly"
    # no coverage dates or counts beyond the row total here: the pack gives structure, the agent queries for facts
    P.append(f"- `{t}` ({T['rows']:,} rows): {T['grain']}. Key: {key}.")
for L in links:
    extra = f"; {L['orphan_count']} value(s) not in the parent: {', '.join('/'.join(map(str, o)) for o in L['orphan_values'])}" if L["orphan_count"] else ""
    P.append(f"- Link: `{L['child']}.{'+'.join(L['child_cols'])}` to `{L['parent']}.{'+'.join(L['parent_cols'])}`, {L['cardinality']}{extra}.")
units = {}
for t, T in tables.items():
    for c, d in T["columns"].items():
        if d["unit"]:
            units.setdefault(d["unit"], []).append(c)
P.append("- Units: " + "; ".join(f"{u}: {', '.join(cs[:6])}{' and more' if len(cs) > 6 else ''}" for u, cs in units.items()) + ".")
empties = [f"{t}.{c}" for t, T in tables.items() for c, d in T["columns"].items() if d["empty"]]
if empties:
    P.append("- Empty in every row: " + ", ".join(empties) + ".")
P += ["", "## 2. Semantic layer (each metric defined once; run its SQL, fill the parameters)", ""]
for m in metrics:
    P.append(f"- `{m['id']}`, {m['name']}: {m['definition']} SQL: `{m['sql']}`. Caveat: {m['caveats']}")
P += ["", "## 3. Ontology: terms and rules", ""]
P.append("Terms: " + "; ".join(f"{T['term']} ({T['meaning']})" for T in S.TERMS) + ".")
P.append("")
P += [f"{i}. {r}" for i, r in enumerate(S.RULES, 1)]
P += ["", "## 4. Knowledge layer", "", "Blind spots:"]
P += [f"- {b['what']}: {b['blind']} {b['agent']}" for b in blind]
P += ["", "Not recorded (stand-in, if any):"]
P += [f"- {r['term']}: " + (f"stand-in is {r['stand_in']}; {r['label']}" if r["stand_in"] else f"no record. {r['label']}") for r in registry]
P += ["", "Questions the records cannot answer, by kind:"] + [f"- {g['text']}" for g in S.GAP_GROUPS]
P += ["", "How to use these layers:"] + [f"- {s}" for s in kl["how_to_use"]]
(out / "pack.md").write_text("\n".join(P) + "\n")
print(ds_dir.name, "->", out, f"pack {len((out / 'pack.md').read_text()):,} chars, {len(metrics)} metrics, {len(S.RULES)} rules")
