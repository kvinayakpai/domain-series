"""Build public/data/ontology/store-014-bindings.ttl: the concept-to-table-to-metric map, as part of the ontology layer.
Reads the concept map (refusal-bench/concept-map/store-014-concept-map.json) and the semantic layer (refusal-bench/semantic-layer/store-014-semantic-layer.json),
and checks every class, property, table, column and metric it names exists. Run: python3 refusal-bench/ontology/build_concept_bindings.py"""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)
import json, re
from pathlib import Path
from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef, XSD
from rdflib.namespace import OWL
ROOT = Path(__file__).resolve().parents[2]; ONT = ROOT / "public/data/ontology"
S14 = Namespace("https://kvinayakpai.github.io/domain-series/ontology/store-014#"); D = Namespace("https://kvinayakpai.github.io/domain-series/ontology/store-014-data#")
B = Namespace("https://kvinayakpai.github.io/domain-series/ontology/store-014-bindings#")
RAW = json.load(open(ROOT / "refusal-bench/concept-map/store-014-concept-map.json")); CM = RAW["concepts"]; SL = {m["id"]: m for m in json.load(open(ROOT / "refusal-bench/semantic-layer/store-014-semantic-layer.json"))}
base = Graph(); base.parse(ONT / "store-014.ttl"); base.parse(ONT / "store-014-data.ttl")
CLASS = {"product": "Product", "item": "Item", "store order": "StoreOrder", "pick": "Pick", "case": "Case", "pallet": "Pallet", "shipment": "Shipment", "receiving": "Receiving", "stock": "Stock", "stock change": "StockChange",
         "forecast": "Forecast", "demand": "Demand", "sale": "Sale", "lost sale": "LostSale", "bill": "Bill", "payment": "PaymentAttempt", "debit": "Debit", "settlement": "Settlement", "complaint": "Complaint", "refund": "Refund"}
STEM = {}  # short table name -> csv stem, from the data model
for stem, t in json.load(open(ROOT / "refusal-bench/data-model/store-014-data-model.json"))["tables"].items(): STEM[t["short"]] = stem
slug = lambda s: re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
tbl = lambda short: D["table_" + STEM[short].replace("-", "_")]; col = lambda short, c: D["col_" + STEM[short].replace("-", "_") + "__" + c]
g = Graph()
for p, ns in (("s14", S14), ("d", D), ("b", B), ("owl", OWL), ("rdfs", RDFS), ("xsd", XSD)): g.bind(p, ns)
ont = URIRef(str(B).rstrip("#")); g.add((ont, RDF.type, OWL.Ontology))
g.add((ont, RDFS.comment, Literal("Concept-to-table-to-metric bindings of the Store 014 ontology: which table and columns hold each concept, whether the record observes or copies, which rules govern it, which metrics measure it, and how each ontology link joins in the records. Generated from refusal-bench/concept-map and the semantic layer.")))
for u in (URIRef(str(S14).rstrip("#")), URIRef(str(D).rstrip("#"))): g.add((ont, OWL.imports, u))
for n, t in (("Metric", "A KPI or calculated metric defined in the semantic layer."), ("LinkBinding", "How an ontology link joins in the records.")): g.add((B[n], RDF.type, OWL.Class)); g.add((B[n], RDFS.comment, Literal(t)))
errs = []
for name, c in CM.items():
    cls = S14[CLASS[name]]
    if (cls, RDF.type, OWL.Class) not in base: errs.append(f"class {cls}")
    g.add((cls, B.meaning, Literal(c["meaning"]))); g.add((cls, B.basis, Literal(c["basis"])))
    for r in c["rules"]: g.add((cls, B.governedByRule, Literal(r, datatype=XSD.integer)))
    if not c["tables"]: g.add((cls, B.recorded, Literal(False)))
    for t in c["tables"]:
        T = tbl(t["table"])
        if (T, RDF.type, D.Table) not in base: errs.append(f"table {T}")
        g.add((cls, B.heldIn, T))
        for cc in [x.strip() for x in t["columns"].split(",")]:
            C = col(t["table"], cc)
            if (C, None, None) not in base: errs.append(f"column {C}")
            g.add((cls, B.heldInColumn, C))
    for m in c["metrics"]:
        if m not in SL: errs.append(f"metric {m}")
        g.add((cls, B.measuredBy, B["metric_" + m]))
for mid, m in SL.items():
    M = B["metric_" + mid]; g.add((M, RDF.type, B.Metric)); g.add((M, RDFS.label, Literal(m["name"]))); g.add((M, B.definition, Literal(m["definition"]))); g.add((M, B.formula, Literal(m["formula"])))
    g.add((M, B.sql, Literal(m["sql"]))); g.add((M, B.area, Literal(m["area"]))); g.add((M, B.layer, Literal(m["layer"]))); g.add((M, B.definedIn, Literal(m["src"])))
    if m.get("unit"): g.add((M, B.unit, Literal(m["unit"])))
    if m.get("caveats"): g.add((M, B.caveat, Literal(m["caveats"])))
    for t in m["sources"]: g.add((M, B.readsTable, tbl(t)))
for lk in RAW["links"]:
    P = S14[lk["link"]]
    if (P, RDF.type, OWL.ObjectProperty) not in base: errs.append(f"link {P}")
    g.add((P, B.joinedBy, Literal(lk["records"]))); g.add((P, B.linkKind, Literal(lk["kind"])))
if errs: sys.exit("ERRORS: " + "; ".join(errs))
out = ONT / "store-014-bindings.ttl"; g.serialize(out, format="turtle"); print(out, len(g), "triples")
