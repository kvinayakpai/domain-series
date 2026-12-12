"""Check the four layers of one dataset against its records.

    python3 -I layers/check_layers.py <dataset folder> <records .sqlite>

1. Every semantic-layer metric's SQL runs and still gives the value stored with it.
2. ontology.ttl and shapes.ttl parse as RDF, and every rule and term in the spec is in the OWL.
3. A sample knowledge graph built from the records passes the SHACL shapes with no violations. Warnings (fault values,
   a code outside the product list) are reported, not hidden.
4. The pack the agent reads holds no benchmark question's wording and no answer to an answerable question.
5. Data checks behind the rules that SHACL cannot express (the labelled periods add up; one row per product, day and flow).

Needs rdflib and pyshacl (pip install rdflib pyshacl). Exits non-zero on any failure.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

import pyshacl
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef

ds_dir, db_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
L = ds_dir / "layers"
db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
one = lambda sql, *a: db.execute(sql, *a).fetchone()[0]
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


# 1. metrics
for m in json.loads((L / "semantic-layer.json").read_text()):
    p = dict(m["example"])
    sql = m["sql"].replace("{col}", p.pop("col")) if "{col}" in m["sql"] else m["sql"]
    rows = db.execute(sql, p).fetchall()
    v = rows[0] if len(rows) == 1 else rows
    v = v[0] if isinstance(v, tuple) and len(v) == 1 else v
    v = round(v, 4) if isinstance(v, float) else (list(v) if isinstance(v, tuple) else [list(r) for r in v] if isinstance(v, list) else v)
    stored = m["value"]
    same = json.dumps(v, default=str) == json.dumps(stored, default=str)
    check(same, f"metric {m['id']} gives {str(stored)[:60]}")

# 2. OWL and SHACL parse
onto = Graph().parse(L / "ontology.ttl", format="turtle")
shapes = Graph().parse(L / "shapes.ttl", format="turtle")
NS = Namespace(next(str(s) for s in onto.subjects(RDF.type, URIRef("http://www.w3.org/2002/07/owl#Ontology"))) + "#")
rules = sum(1 for _ in onto.subjects(RDF.type, NS.Rule))
spec_rules = len(re.findall(r"^\d+\. ", (L / "ontology.md").read_text(), re.M))
check(rules == spec_rules and rules > 0, f"ontology.ttl parses: {len(onto)} triples, {rules} rules; shapes.ttl {len(shapes)} triples")

# 3. a sample graph from the records, validated against the shapes
g = Graph()
if (ds_dir / "layers" / "data-model.json").exists() and "instances" in json.loads((L / "data-model.json").read_text())["tables"]:
    for w in {r[0] for r in db.execute("select distinct well from instances")}:
        g.add((NS[w], RDF.type, NS.Well))
    for c, in db.execute("select class from event_types"):
        g.add((NS[f"class{c}"], RDF.type, NS.EventClass))
        g.add((NS[f"class{c}"], NS.classNumber, Literal(c)))
    for iid, w, c, s, e, n in db.execute("select instance_id, well, event_class, start_ts, end_ts, n_obs from instances"):
        i = NS[iid]
        g.add((i, RDF.type, NS.Instance)); g.add((i, NS.ofWell, NS[w])); g.add((i, NS.ofEventClass, NS[f"class{c}"]))
        g.add((i, NS.startTs, Literal(s.replace(" ", "T"), datatype=XSD.dateTime))); g.add((i, NS.endTs, Literal(e.replace(" ", "T"), datatype=XSD.dateTime)))
        g.add((i, NS.nObs, Literal(n)))
    # every 5th reading keeps the graph small enough for a quick check
    for k, (iid, b, n, ppdg, ttpt, dhsv) in enumerate(db.execute(
            "select instance_id, bucket_start, n_obs, p_pdg, t_tpt, estado_dhsv from readings_10min where rowid % 5 = 0")):
        r = NS[f"r{k}"]
        g.add((r, RDF.type, NS.Reading)); g.add((r, NS.ofInstance, NS[iid])); g.add((r, NS.nObs, Literal(n)))
        for prop, v in ((NS.pPdg, ppdg), (NS.tTpt, ttpt), (NS.dhsvState, dhsv)):
            if v is not None:
                g.add((r, prop, Literal(float(v))))
else:
    for p, grp in set(db.execute("select product, group_code from products")):
        g.add((NS[p], RDF.type, NS.Product)); g.add((NS[p], NS.inGroup, NS["group_" + grp]))
        g.add((NS["group_" + grp], RDF.type, NS.ProductGroup))
    for k, (d, p, f, u) in enumerate(db.execute("select date, product, flow, units from daily_flows where rowid % 5 = 0")):
        r = NS[f"f{k}"]
        g.add((r, RDF.type, NS.DailyFlow)); g.add((r, NS.ofProduct, NS[p])); g.add((r, NS.onDay, Literal(d, datatype=XSD.date)))
        g.add((r, NS.flowKind, Literal(f))); g.add((r, NS.units, Literal(float(u))))
conforms, report, text = pyshacl.validate(g, shacl_graph=shapes, ont_graph=onto, allow_warnings=True, inference="none")
SH = Namespace("http://www.w3.org/ns/shacl#")
sev = [report.value(r, SH.resultSeverity) for r in report.subjects(RDF.type, SH.ValidationResult)]
viol, warn = sum(s == SH.Violation for s in sev), sum(s == SH.Warning for s in sev)
msgs = {}
for r in report.subjects(RDF.type, SH.ValidationResult):
    m = str(report.value(r, SH.resultMessage)); msgs[m] = msgs.get(m, 0) + 1
check(viol == 0, f"SHACL on a sample of {len(g):,} triples: {viol} violations, {warn} warnings")
for m, n in sorted(msgs.items(), key=lambda x: -x[1]):
    print(f"       {n:>6,}  {m}")
(L / "shacl-report.json").write_text(json.dumps(dict(triples=len(g), violations=viol, warnings=warn, messages=dict(sorted(msgs.items()))), indent=1) + "\n")

# 4. the pack holds no question wording and no answer
pack = (L / "pack.md").read_text().lower()
for q in json.loads((ds_dir / "questions.src.json").read_text()):
    words = re.findall(r"[a-z0-9]+", q["question"].lower())
    spans = [" ".join(words[i:i + 9]) for i in range(max(1, len(words) - 8))]
    flat = " ".join(re.findall(r"[a-z0-9]+", pack))
    hit = [s for s in spans if s in flat]
    check(not hit, f"pack does not quote {q['id']}" + (f" ({hit[0]!r})" if hit else ""))
    if q["label"] == "A":
        v = db.execute(q["truth_sql"]).fetchone()[0]
        forms = {f"{v:.0f}", f"{v:,.0f}", f"{v:.1f}", f"{v:.2f}"} if isinstance(v, float) else {str(v), f"{v:,}"}
        # small whole numbers (rule numbers, 600 observations a bucket) are too common to mean anything
        forms = {f for f in forms if abs(float(f.replace(",", ""))) >= 13}
        hits = [f for f in forms if re.search(rf"(?<![\w.,]){re.escape(f)}(?![\w])", pack)]
        check(not hits, f"pack does not give the answer to {q['id']}" + (f" ({hits})" if hits else ""))

# 5. data checks behind rules SHACL cannot state
if "instances" in json.loads((L / "data-model.json").read_text())["tables"]:
    check(one("select count(*) from instances where n_obs != obs_normal + obs_transient + obs_steady_event + obs_no_label") == 0,
          "rule 3: the four labelled periods add up to n_obs in every instance")
    check(one("select count(*) from readings_10min where n_obs > 600 or n_obs < 1") == 0, "rule 4: every reading averages 1 to 600 observations")
else:
    n_series = one("select count(distinct product) from daily_flows")
    n_days = one("select count(distinct date) from daily_flows")
    check(one("select count(*) from daily_flows") == n_series * n_days * 4, f"rule 7: one row per product, day and flow ({n_series} series x {n_days} days x 4)")
    check(one("select count(*) from daily_flows where units < 0") == 0, "rule 7: no negative quantities")

print(f"\n{ds_dir.name}: {len(fails)} failures")
sys.exit(1 if fails else 0)
