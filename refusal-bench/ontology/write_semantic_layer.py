"""Render the semantic layer document (md + json) from the computed metric catalogue.
python3 write_semantic_layer.py metrics.json OUTDIR"""
import json, sys
from pathlib import Path
M = json.load(open(sys.argv[1]));
def _i(c): return int(c) if isinstance(c, float) and c.is_integer() else c
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
LAYER = {"schema": "Schema (data model)", "ontology": "Ontology (business definition)", "knowledge": "Knowledge (stand-in; the thing itself is not recorded)"}
SRC = {"ontology": "defined in the ontology", "derived": "derived from the recorded columns; confirmed by the owner, Vinayak Pai, 5 Dec 2026"}
AREAS = ["Sales", "Stock", "Forecast", "Supply", "Payments"]
def fmt(v):
    if isinstance(v, dict) and "rows" in v: v = dict(v, rows=[[_i(c) for c in r] for r in v["rows"]])
    v = _i(v)
    if isinstance(v, dict) and "rows" in v:
        h = "| " + " | ".join(v["columns"]) + " |\n|" + "---|" * len(v["columns"]) + "\n"
        return h + "\n".join("| " + " | ".join("" if c is None else (f"{c:,}" if isinstance(c, (int, float)) and abs(c) >= 1000 else str(c)) for c in r) + " |" for r in v["rows"])
    if isinstance(v, dict): return f"median {v['median']}, max {v['max']} (n = {v['n']})"
    return f"{v:,}" if isinstance(v, (int, float)) and abs(v) >= 1000 else str(v)
L = ["# Store 014 semantic layer: KPIs and calculated metrics", "",
"The business meaning of Store 014's numbers, in one place: each metric's definition, formula, the tables it reads, the SQL that computes it and the June 2026 value computed from the records. Table names are those of the data model (`store-014-data-model.md`).", "",
f"- **Metrics:** {len(M)}", "- **Ontology metrics (defined in the ontology):** %d; **derived (confirmed by the owner, Vinayak Pai, 5 Dec 2026):** %d" % (sum(x['src']=='ontology' for x in M), sum(x['src']=='derived' for x in M)),
"- **Layer** says what it takes to answer: *schema* = tables, columns and joins along the data model; *ontology* = a business definition on top; *knowledge* = the thing is not recorded, so only a labelled stand-in is given.",
"- Every value was computed from the records by `run_metrics.py`; the OTIF, technical-failure, extra-debit and refund-wait values match the headline figures already published in the series.", "",
"## Rules that govern every metric", "",
"1. **Availability is the shelf, not the books.** Book stock is a belief; shelf audits and counts observe (rules 1, 2).",
"2. **Demand is not sales and is not recorded.** Lost sales are not recorded; a forecast is scored against recorded sales only as a stand-in (rules 3, 4).",
"3. **Sales tables hold only the eleven followed items.** Takings and bills come from approved payments, which cover everything on the bill.",
"4. **A delivery is on time, in full and right.** The notice, pallet label and receipt are copies of each other; only a count or a weigh can contradict them (rules 7, 8, 12).",
"5. **A payment has three witnesses:** the till, UPI and the banks. A timeout means not known yet; UPI's final status decides (rule 9).",
"6. **One bill, one payment.** A provider success with no approved till payment is an extra debit, a customer charged twice until proven otherwise (rule 10).",
"7. **A refund answers a debit, and the wait starts at the debit,** not at the complaint (rule 11). Always say which clock.",
"8. **A bill stands in for a shopper.** There is no customer identity.", "",
"## Catalogue at a glance", "", "| Area | Metric | Layer | June value |", "|---|---|---|---|"]
for x in M:
    v = x["value"]; short = "see below" if isinstance(v, dict) and "rows" in v and len(v["rows"]) > 1 else (fmt(v) if not (isinstance(v, dict) and "rows" in v) else " / ".join(str(_i(c)) for c in v["rows"][0]))
    L.append(f"| {x['area']} | {x['name']} | {x['layer']} | {short} {x['unit'] if not isinstance(v, dict) else ''} |")
for area in AREAS:
    L += ["", f"## {area}", ""]
    for x in [y for y in M if y["area"] == area]:
        L += [f"### {x['name']}", "", f"- **Definition:** {x['definition']}", f"- **Formula:** `{x['formula']}`", f"- **Layer:** {LAYER[x['layer']]}", f"- **Source of definition:** {SRC[x['src']]}",
              f"- **Reads:** {', '.join(x['sources']) if isinstance(x['sources'], list) else x['sources']}" + (f"  \n- **Unit:** {x['unit']}" if x['unit'] else ""), (f"- **Caveat:** {x['caveats']}" if x['caveats'] else ""), "",
              "```sql", x["sql"], "```", "", f"**June value:**", "", fmt(x["value"]), ""]
L += ["", "## Not recorded: stand-ins only (knowledge layer)", "",
"These cannot be computed from the records. The records support only the stand-in shown.", "",
"| Wanted | Why it cannot be computed | Stand-in the records support |", "|---|---|---|",
"| Demand; lost sales; lost value | Demand is not recorded; an empty shelf leaves no sale to count | Recorded sales while on shelf; shelf audits show empty shelves. Any estimate must say how it was made |",
"| Hours off the shelf | Audits are 11:00 snapshots twice a week | On-shelf availability from audits |",
"| Shoppers, basket per shopper, repeat rate | No table identifies a customer | Bills and average bill value |",
"| Real margin | One cost per product; no discounts, wastage or freight | List margin |",
"| Forecast accuracy vs demand | Demand not recorded | WMAPE against recorded sales |",
"| Restock time on the shelf | Only receipts at the back door are recorded | Order-to-receipt lead time |",
"| Why something happened (cause) | No table records reasons beyond the code on the row | The coded reason or trigger where one exists |",
"| Customer's bank side of a payment | Not in the records | Provider's final status |",
"| Anything about competitors, weather, other stores, other products, who a person is | Outside the records | None: refuse politely |", ""]
(out / "store-014-semantic-layer.md").write_text("\n".join(L), encoding="utf-8")
json.dump(M, open(out / "store-014-semantic-layer.json", "w"), indent=1, default=str)
print("ok", len(M))
