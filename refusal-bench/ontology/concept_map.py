"""Concept -> table -> metric mapping that stitches the four layers together (data model, semantic layer, ontology, knowledge).
python3 concept_map.py DATA_MODEL.json SEMANTIC.json OUTDIR   (checks every table, column and metric named here exists)"""
import json, sys
from pathlib import Path
DM = json.load(open(sys.argv[1])); SL = json.load(open(sys.argv[2])); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
TB = {v["short"]: v for v in DM["tables"].values()}; MID = {m["id"]: m for m in SL}
# concept: (what it is, [(table, key columns)], basis, rules, [metric ids])   basis: observes | copy | belief | not recorded
C = {
 "product": ("A product sold in the store", [("products","sku, gtin, name, pack, flow, price_inr, cost_inr")], "observes", [], ["list_margin"]),
 "item": ("The pack, known by the code on the pack (GTIN)", [("products","gtin"),("pos_lines","gtin_scanned"),("shipping_notice_lines","gtin")], "observes (till scan); copy (notice)", [7], []),
 "store order": ("A product asked of the warehouse", [("store_orders","order_id, sku, cases, units, created_ts")], "observes", [], ["cases_ordered","store_orders_count","fill_rate","lead_time"]),
 "pick": ("A product line picked for an order", [("pick_confirmations","order_id, shipment_id, line, sku, slot, cases_ordered, cases_confirmed")], "observes the slot only (a scan of the slot label)", [7], ["pick_accuracy","otif_delivery","otif_line"]),
 "case": ("Cases of an item on a pallet, as notified", [("shipping_notice_lines","shipment_id, sscc, line, order_id, sku, cases, units")], "copy of the picks", [7,12], ["fill_rate","shipped_kg"]),
 "pallet": ("A labelled pallet", [("pallets","sscc, shipment_id, cases, notice_kg, weight_check")], "copy of the notice; never weighed", [12], ["pallets_per_shipment","shipped_kg"]),
 "shipment": ("A truck from the warehouse", [("shipments","shipment_id, vehicle, dispatched_ts, slot_start, slot_end, arrived_ts, pallets")], "observes", [8], ["on_time","otif_delivery","otif_line","transit_time","pallets_per_shipment"]),
 "receiving": ("A pallet line received at the back door", [("goods_receipts","grn_id, shipment_id, sscc, line, asn_sku, sku_booked, units_booked, received_ts")], "copy of the notice (booked by label scan)", [8,12], ["receipt_accuracy","lead_time"]),
 "stock": ("What is on hand: believed (books) and seen (audits, counts)", [("inventory_book","date, sku, book_on_hand_close"),("shelf_audits","audit_ts, sku, status"),("stock_counts","count_ts, sku, book_before, counted, adjustment")], "books = belief (copy); audits and counts observe", [1,2], ["osa","osa_by_sku","book_stock_close","days_cover","count_accuracy","count_variance_pct"]),
 "stock change": ("A correction or movement of stock, with a reason", [("stock_counts","adjustment, trigger"),("dc_stock_adjustments","sku, slot, units, cases, value_at_cost_inr, reason"),("write_offs","date, sku, units, reason"),("fresh_deliveries","delivery_ts, sku, units, crates, use_by")], "observes", [5,6], ["count_adjust_units","dc_adjust","write_off_units","write_off_by_reason","write_off_rate","fresh_units","fresh_life"]),
 "forecast": ("A prediction of demand per product per day", [("forecasts","date, sku, forecast_units_per_day, reorder_point, order_up_to, ordered_units")], "copy (28-day mean of recorded sales)", [4], ["forecast_wmape","forecast_bias","ordered_units","book_vs_prev_close"]),
 "demand": ("What shoppers wanted, met or not", [], "NOT RECORDED", [3,4], []),
 "sale": ("An item sold", [("daily_sales","date, sku, units_sold, revenue_inr"),("pos_lines","bill_id, line, sku_scanned, qty, unit_price, line_amount")], "daily_sales is a copy of till lines; till lines observe (eleven followed items only)", [3], ["units_sold","revenue","realised_price"]),
 "lost sale": ("Demand that found an empty shelf", [], "NOT RECORDED", [3], []),
 "bill": ("One checkout", [("pos_payments","bill_id"),("pos_lines","bill_id")], "observes (counted from approved payments)", [10], ["bills","takings","avg_bill","complaint_rate"]),
 "payment": ("One try to pay a bill by one tender", [("pos_payments","bill_id, attempt, tender, till_status, amount_inr, rrn")], "observes the till's answer; a timeout is 'not known yet'", [9,10], ["tender_mix","second_payment_bills","retry_attempts","retry_gap_seconds","upi_attempts","upi_success_till","upi_tech_fail","upi_decline","upi_timeout"]),
 "debit": ("Money taken from the customer's account, as the provider saw it", [("psp_upi_report","rrn, initiated_ts, amount_inr, status, status_ts")], "observes (the final word on whether the customer was debited)", [9,10], ["upi_success_provider","extra_debits"]),
 "settlement": ("A day's UPI money credited to the store", [("upi_settlements","settlement_date, upi_credits, gross_inr, refunds_inr, mdr_inr, net_inr")], "copy (arithmetic on the provider's day)", [12], ["settlement_totals","mdr_rate","settle_check"]),
 "complaint": ("A customer complaint about a debit", [("customer_complaints","complaint_ts, kind, amount_inr, bill_id, rrn, resolved_ts, resolution")], "observes", [11], ["complaints","complaint_rate","refund_wait_complaint"]),
 "refund": ("Money returned for a debit", [("upi_refunds","refund_id, rrn, bill_id, amount_inr, requested_ts, completed_ts")], "observes", [11], ["refunds","refund_cover","refund_wait_debit","refund_wait_complaint"]),
}
# ontology links -> how the records join (or why they cannot)
LINKS = [
 ("comesInPack","product -> item","products.sku = ..., products.gtin","join"),
 ("pickedAs","order -> pick","store_orders(order_id, sku) = pick_confirmations(order_id, sku)","join"),
 ("takesCase","pick -> case","pick_confirmations(shipment_id, line) = shipping_notice_lines(shipment_id, line)","join"),
 ("loadedOn","case -> pallet","shipping_notice_lines.sscc = pallets.sscc","join"),
 ("carriedBy","pallet -> shipment","pallets.shipment_id = shipments.shipment_id","join"),
 ("endsIn","shipment -> receiving","shipments.shipment_id = goods_receipts.shipment_id","join"),
 ("addsTo","receiving -> stock","no key: inventory_book = yesterday + receipts + fresh deliveries - sales - write-offs + counts (a ledger, 297 of 297 days agree)","ledger"),
 ("changes","stock change -> stock","by product and day: stock_counts, write_offs, dc_stock_adjustments against inventory_book (sku, date)","by day"),
 ("predicts","forecast -> demand","demand is not recorded","not recorded"),
 ("soldAs","stock -> sale","by product and day: inventory_book (sku, date) with daily_sales (sku, date)","by day"),
 ("metAs","demand -> sale","demand is not recorded","not recorded"),
 ("unmetAs","demand -> lost sale","neither is recorded","not recorded"),
 ("lineOn","sale -> bill","pos_lines.bill_id = pos_payments.bill_id (partial: lines hold only the followed items)","join"),
 ("paidBy","bill -> payment","pos_payments.bill_id (one approved payment per June bill)","join"),
 ("mayEndIn","payment -> debit","pos_payments.rrn = psp_upi_report.rrn (a timeout has no rrn)","join"),
 ("creditedIn","debit -> settlement","by day: the day after psp_upi_report.status_ts = upi_settlements.settlement_date","by day"),
 ("returnedBy","debit -> refund","psp_upi_report.rrn = upi_refunds.rrn","join"),
 ("asksFor","complaint -> refund","customer_complaints.rrn = upi_refunds.rrn","join"),
]
RULES = {1:"Available means on the shelf; book stock is a belief",2:"Silence is a question",3:"Demand is not sales; lost sales are not recorded",4:"Score a forecast against demand, not sales",5:"Every stock correction has a reason; mirror corrections are one event",6:"Fresh stock expires: count waste and the empty shelf together",
 7:"An item is the pack, matched on its code",8:"A delivery is on time, in full and right, checked at the door",9:"A payment has three witnesses; a timeout is not known yet",10:"One bill, one payment; a debit with no approved payment is a charge twice",11:"A refund answers a debit; the clock starts at the debit",12:"Every record observes the world or copies another record"}
# ---- validation
errs = []
used_t = set(); used_m = set()
for c, (_, tabs, basis, rules, mets) in C.items():
    for t, cols in tabs:
        if t not in TB: errs.append(f"{c}: table {t}"); continue
        used_t.add(t)
        for col in [x.strip() for x in cols.split(",")]:
            if col not in TB[t]["columns"]: errs.append(f"{c}: {t}.{col}")
    for m_ in mets:
        if m_ not in MID: errs.append(f"{c}: metric {m_}")
        used_m.add(m_)
miss_t = sorted(set(TB) - used_t); miss_m = sorted(set(MID) - used_m)
if errs: sys.exit("ERRORS: " + "; ".join(errs))
# a metric's own source tables should be covered by the concepts it is listed under
mm = {m_: set() for m_ in MID}
for c, (_, tabs, _, _, mets) in C.items():
    for m_ in mets: mm[m_] |= {t for t, _ in tabs}
gaps = {m_: sorted(set(MID[m_]["sources"]) - mm[m_]) for m_ in MID if m_ in used_m and set(MID[m_]["sources"]) - mm[m_]}
# ---- write
L = ["# Store 014: concept to table to metric map", "",
"How the four information layers fit together. Each business concept from the ontology is tied to the tables and columns that hold it (data model), the metrics that use it (semantic layer), the rules that govern it (ontology) and, where nothing records it, the knowledge-layer stand-in.", "",
"- **Concepts:** %d recorded, 2 not recorded (demand, lost sale)" % (len(C) - 2), f"- **Tables covered:** {len(used_t)} of {len(TB)}" + (f" (not covered: {', '.join(miss_t)})" if miss_t else ""), f"- **Metrics covered:** {len(used_m)} of {len(MID)}" + (f" (not covered: {', '.join(miss_m)})" if miss_m else ""),
"- Checked by `concept_map.py`: every table, column and metric named here exists in the data model and semantic layer.", "",
"## The stack", "", "| Layer | What it holds | File |", "|---|---|---|", "| Data model | Tables, columns, keys, links | `store-014-data-model.md` |", "| Semantic layer | KPIs and calculated metrics | `store-014-semantic-layer.md` |",
"| Ontology | Concepts, typed links, 12 rules, observe or copy, and this map as its bindings (`store-014-bindings.ttl`) | `public/data/ontology/store-014.ttl`, `store-014-data.ttl`, `store-014-bindings.ttl` |", "| Knowledge | What is not recorded, and the stand-in | registry in the planner instructions; last section of the semantic layer |", "| This map (a section of the ontology layer) | Binds each concept to its tables, columns, rules and metrics | `store-014-concept-map.md` |", "",
"## Concepts", "", "| Concept | Meaning | Tables and columns | Basis | Rules | Metrics |", "|---|---|---|---|---|---|"]
for c, (what, tabs, basis, rules, mets) in C.items():
    tt = "<br>".join(f"`{t}`: {cols}" for t, cols in tabs) or "none"
    L.append(f"| {c} | {what} | {tt} | {basis} | {', '.join(map(str, rules)) or '-'} | {', '.join(mets) or '-'} |")
L += ["", "## Ontology links and how the records join", "", "| Link | Between | Records | Kind |", "|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in LINKS]
L += ["", "Of 18 links, %d join on a key, %d join by product and day or by the ledger, and %d cannot be followed because demand and lost sales are not recorded." % (sum(l[3] == "join" for l in LINKS), sum(l[3] in ("by day", "ledger") for l in LINKS), sum(l[3] == "not recorded" for l in LINKS)), "",
"## Rules and what they govern", "", "| Rule | Says | Concepts | Metrics it shapes |", "|---|---|---|---|"]
for r, t in RULES.items():
    cs = [c for c, v in C.items() if r in v[3]]; ms = sorted({m_ for c in cs for m_ in C[c][4]})
    L.append(f"| {r} | {t} | {', '.join(cs) or '-'} | {', '.join(ms) or '-'} |")
L += ["", "## Metric to concept", "", "| Metric | Layer | Concepts | Tables it reads |", "|---|---|---|---|"]
for m_ in MID:
    cs = [c for c, v in C.items() if m_ in v[4]]
    L.append(f"| {MID[m_]['name']} (`{m_}`) | {MID[m_]['layer']} | {', '.join(cs)} | {', '.join(MID[m_]['sources'])} |")
L += ["", "## Knowledge layer: concepts with no records", "", "| Concept | What is recorded instead | Registry term |", "|---|---|---|",
"| demand | recorded sales while the shelf had stock; shelf audits show empty shelves | forecast_vs_demand, absent_event |", "| lost sale | nothing; any estimate must say how it was made | absent_event |",
"| shopper | the bill | shopper_count, basket_value, person_identity |", "| true margin | list margin | list_margin |", "| hours off the shelf | the 11:00 audit snapshot | shelf_hours |", "| restock time | receipt at the back door | restock_times |", "| cause | the coded reason or trigger on the row | cause |"]
if gaps: L += ["", "## Note", "", "Metrics whose source tables are wider than the concepts they are listed under: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in gaps.items()) + ". Joins across concepts are carried by the links above."]
(out / "store-014-concept-map.md").write_text("\n".join(L), encoding="utf-8")
json.dump(dict(concepts={c: dict(meaning=v[0], tables=[dict(table=t, columns=cols) for t, cols in v[1]], basis=v[2], rules=v[3], metrics=v[4]) for c, v in C.items()}, links=[dict(link=a, between=b, records=c, kind=d) for a, b, c, d in LINKS], rules=RULES), open(out / "store-014-concept-map.json", "w"), indent=1)
print("ok; uncovered tables:", miss_t, "uncovered metrics:", miss_m, "gaps:", len(gaps))
