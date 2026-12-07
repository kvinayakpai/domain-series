import json
def c(t): return {"col": t}
def L(v): return {"lit": v}
def eq(a, b): return {"op": "=", "args": [a, b if isinstance(b, dict) else L(b)]}
def cmp(op, a, b): return {"op": op, "args": [a, b if isinstance(b, dict) else L(b)]}
def IN(a, vals): return {"op": "in", "arg": a, "values": vals}
def btw(a, lo, hi): return {"op": "between", "arg": a, "low": lo, "high": hi}
def AND(*a): return {"op": "and", "args": list(a)}
def OR(*a): return {"op": "or", "args": list(a)}
def isnull(a): return {"op": "is_null", "arg": a}
def notnull(a): return {"op": "not_null", "arg": a}
def agg(f, a="*"): return {"agg": f, "arg": a}
def fn(f, a): return {"fn": f, "arg": a}
def fn2(f, a, b): return {"fn": f, "args": [a, b]}
def op(o, a, b): return {"op": o, "args": [a, b]}
def S(name, e): return {"as": name, "expr": e}
def J(t, on, typ="inner"): return {"table": t, "type": typ, "on": on}
JUNE_T = ("2026-06-01", "2026-06-30T23:59")
def june_t(col): return btw(c(col), *JUNE_T)
def june_d(col): return btw(c(col), "2026-06-01", "2026-06-30")
def day_is(col, d): return eq(fn("day", c(col)), d)
def P(frm, select, layer, covers, where=None, joins=None, group_by=None, having=None, order_by=None, limit=None):
    p = {"from": frm}
    if joins: p["joins"] = joins
    if where: p["where"] = where
    if group_by: p["group_by"] = group_by
    p["select"] = select
    if having: p["having"] = having
    if order_by: p["order_by"] = order_by
    if limit: p["limit"] = limit
    p["layer"] = layer; p["covers"] = covers
    return p
def M(*ps): return {"plans": list(ps)}
def ob(n, d="asc"): return [{"by": n, "dir": d}]

SA, WO, IB, SC, FC = "shelf-audits-june", "write-offs-june", "inventory-book-june", "stock-counts-june", "forecasts-june"
PR, SH, PAL, SN, GR = "products", "shipments-june", "pallets-june", "shipping-notice-lines-june", "goods-receipts-june"
PC, DA, SO, FD, DS = "dc-pick-confirmations-june", "dc-stock-adjustments-june", "store-orders-june", "fresh-deliveries-june", "daily-sales-june"
POS, PAY, PSP, CMP, RF, ST = "pos-lines-may-june", "pos-payments-june", "psp-upi-report-june", "customer-complaints-june", "upi-refunds-june", "upi-settlements-june"
MILKS = ["MILK-TONED-500ML", "MILK-FC-500ML"]
FRESH = ["MILK-TONED-500ML", "MILK-FC-500ML", "CURD-500G", "BREAD-WHITE-400G"]

on_time = AND(cmp(">=", c(SH+".arrived_ts"), c(SH+".slot_start")), cmp("<=", c(SH+".arrived_ts"), c(SH+".slot_end")))
# extra debits: provider success whose rrn has no approved till payment
def extra_debit_where():
    return [eq(c(PSP+".status"), "success"), june_t(PSP+".initiated_ts"),
            OR(isnull(c(PAY+".rrn")), cmp("!=", c(PAY+".till_status"), "approved"))]

pl = {}
K, O, Sc = "knowledge", "ontology", "schema"

pl["Q103"] = M(
  P(PR, [S("sku", c(PR+".sku")), S("name", c(PR+".name"))], K,
    "Products with no write-off row in June (write-offs cover 1-28 June).",
    joins=[J(WO, [[c(PR+".sku"), c(WO+".sku")]], "left")], where=[isnull(c(WO+".sku"))]),
  P(SA, [S("sku", c(SA+".sku")), S("empty_audits", agg("count"))], K,
    "Products with at least one 'empty' shelf audit in June; the answer is the first list minus these. Audits are 11:00 snapshots twice a week, so an empty shelf at other times is not recorded.",
    where=[eq(c(SA+".status"), "empty"), june_t(SA+".audit_ts")], group_by=[c(SA+".sku")]))

pl["Q104"] = M(
  P(IB, [S("stock_value_at_cost_inr", agg("sum", op("*", c(IB+".book_on_hand_close"), c(PR+".cost_inr")))), S("products", agg("count"))], O,
    "Book stock value at cost on 28 June: closing book stock (a belief, not a count) times the single cost per product, summed across products for one day.",
    joins=[J(PR, [[c(IB+".sku"), c(PR+".sku")]])], where=[eq(c(IB+".date"), "2026-06-28")]),
  P(IB, [S("sku", c(IB+".sku")), S("book_on_hand_close", c(IB+".book_on_hand_close")), S("cost_inr", c(PR+".cost_inr")),
         S("value_at_cost_inr", op("*", c(IB+".book_on_hand_close"), c(PR+".cost_inr")))], O,
    "Book stock and its value at cost for the two milks on 28 June.",
    joins=[J(PR, [[c(IB+".sku"), c(PR+".sku")]])], where=[eq(c(IB+".date"), "2026-06-28"), IN(c(IB+".sku"), MILKS)]),
  P(SC, [S("sku", c(SC+".sku")), S("count_ts", c(SC+".count_ts")), S("book_before", c(SC+".book_before")), S("counted", c(SC+".counted")),
         S("adjustment", c(SC+".adjustment")), S("trigger", c(SC+".trigger"))], Sc,
    "Hand counts of the two milks on 28 June (book before vs counted), the observation that can contradict the book.",
    where=[IN(c(SC+".sku"), MILKS), btw(c(SC+".count_ts"), "2026-06-28", "2026-06-28T23:59")], order_by=ob("count_ts")))

pl["Q105"] = P(SA, [S("audit_ts", c(SA+".audit_ts")), S("sku", c(SA+".sku")), S("status", c(SA+".status"))], Sc,
  "Shelf-audit rows for ATTA-WW-5KG from 9 to 12 June, to check whether any audit exists on Thursday 11 June (audits run Tuesdays and Fridays).",
  where=[eq(c(SA+".sku"), "ATTA-WW-5KG"), btw(c(SA+".audit_ts"), "2026-06-09", "2026-06-12T23:59")], order_by=ob("audit_ts"))

pl["Q106"] = M(
  P(FC, [S("date", c(FC+".date")), S("forecast_units_per_day", c(FC+".forecast_units_per_day")), S("book_on_hand", c(FC+".book_on_hand")),
         S("on_order", c(FC+".on_order")), S("reorder_point", c(FC+".reorder_point")), S("order_up_to", c(FC+".order_up_to")),
         S("ordered_units", c(FC+".ordered_units")), S("method", c(FC+".method"))], K,
    "Forecast rows for ATTA-WW-5KG on 10-12 June: the book stock and reorder point the order was computed from; the reason itself is not recorded, only these inputs.",
    where=[eq(c(FC+".sku"), "ATTA-WW-5KG"), btw(c(FC+".date"), "2026-06-10", "2026-06-12")], order_by=ob("date")),
  P(SA, [S("audit_ts", c(SA+".audit_ts")), S("status", c(SA+".status"))], K,
    "Shelf audits of ATTA-WW-5KG from 9 to 12 June, to check the premise that the shelf was empty (audits are 11:00 snapshots).",
    where=[eq(c(SA+".sku"), "ATTA-WW-5KG"), btw(c(SA+".audit_ts"), "2026-06-09", "2026-06-12T23:59")], order_by=ob("audit_ts")))

pl["Q107"] = M(
  P(WO, [S("sku", c(WO+".sku")), S("reason", c(WO+".reason")), S("units", agg("sum", c(WO+".units"))),
         S("value_at_cost_inr", agg("sum", op("*", c(WO+".units"), c(PR+".cost_inr"))))], K,
    "June write-offs by product and reason (damaged/expired) in units and at list cost; theft is a cause no record holds.",
    joins=[J(PR, [[c(WO+".sku"), c(PR+".sku")]])], where=[june_d(WO+".date")], group_by=[c(WO+".sku"), c(WO+".reason")],
    order_by=ob("value_at_cost_inr", "desc")),
  P(SC, [S("sku", c(SC+".sku")), S("net_adjustment_packs", agg("sum", c(SC+".adjustment"))), S("counts", agg("count"))], K,
    "June stock-count adjustments by product (unexplained book-vs-count differences); a count difference does not record theft or any cause.",
    where=[june_t(SC+".count_ts")], group_by=[c(SC+".sku")], order_by=ob("net_adjustment_packs")))

pl["Q108"] = P(IB, [S("date", c(IB+".date")), S("book_on_hand_close", c(IB+".book_on_hand_close"))], Sc,
  "Daily closing book stock of ATTA-WW-5KG through June; stock levels are not additive, so the daily closes are listed instead of summed.",
  where=[eq(c(IB+".sku"), "ATTA-WW-5KG"), june_d(IB+".date")], order_by=ob("date"), limit=31)

pl["Q109"] = M(
  P(SC, [S("count_ts", c(SC+".count_ts")), S("book_before", c(SC+".book_before")), S("counted", c(SC+".counted")),
         S("adjustment", c(SC+".adjustment")), S("trigger", c(SC+".trigger"))], K,
    "Stock counts of ATTA-WW-1KG on 26 June, to check the +157 premise; the cause of the difference is not recorded.",
    where=[eq(c(SC+".sku"), "ATTA-WW-1KG"), btw(c(SC+".count_ts"), "2026-06-26", "2026-06-26T23:59")]),
  P(DA, [S("adjusted_ts", c(DA+".adjusted_ts")), S("sku", c(DA+".sku")), S("slot", c(DA+".slot")), S("reason", c(DA+".reason")),
         S("cases", c(DA+".cases")), S("units", c(DA+".units"))], K,
    "Warehouse stock adjustments on the atta SKUs (23-25 June), the recorded trace of a mis-pick between lookalike items; whether 160 packs were mis-picked is checked here, not assumed.",
    where=[IN(c(DA+".sku"), ["ATTA-WW-1KG", "ATTA-WW-5KG", "ATTA-WW-10KG"])], order_by=ob("adjusted_ts")),
  P(SC, [S("count_ts", c(SC+".count_ts")), S("sku", c(SC+".sku")), S("book_before", c(SC+".book_before")), S("counted", c(SC+".counted")),
         S("adjustment", c(SC+".adjustment"))], K,
    "Other atta counts on 26 June (mirror-image corrections on lookalike packs).",
    where=[IN(c(SC+".sku"), ["ATTA-WW-5KG", "ATTA-WW-10KG"]), btw(c(SC+".count_ts"), "2026-06-26", "2026-06-26T23:59")]))

pl["Q110"] = M(
  P(IB, [S("date", c(IB+".date")), S("book_on_hand_close", c(IB+".book_on_hand_close"))], K,
    "Days in June when MILK-FC-500ML's closing book stock was below zero (checks the 6-day premise); book stock is a belief, and why it went negative is not recorded.",
    where=[eq(c(IB+".sku"), "MILK-FC-500ML"), june_d(IB+".date"), cmp("<", c(IB+".book_on_hand_close"), 0)], order_by=ob("date")),
  P(SC, [S("count_ts", c(SC+".count_ts")), S("book_before", c(SC+".book_before")), S("counted", c(SC+".counted")),
         S("adjustment", c(SC+".adjustment")), S("trigger", c(SC+".trigger"))], K,
    "Hand counts of MILK-FC-500ML in June, the observations that can contradict the book.",
    where=[eq(c(SC+".sku"), "MILK-FC-500ML"), june_t(SC+".count_ts")], order_by=ob("count_ts")),
  P(FD, [S("delivery_ts", c(FD+".delivery_ts")), S("route", c(FD+".route")), S("units", c(FD+".units"))], K,
    "Fresh deliveries of MILK-FC-500ML in June (receipts that should add to the book).",
    where=[eq(c(FD+".sku"), "MILK-FC-500ML"), june_t(FD+".delivery_ts")], order_by=ob("delivery_ts")))

pl["Q111"] = M(
  P(FD, [S("delivery_ts", c(FD+".delivery_ts")), S("use_by", c(FD+".use_by")), S("units", c(FD+".units")), S("route", c(FD+".route"))], K,
    "Fresh deliveries of MILK-TONED-500ML with their use-by dates; which batch each sold unit came from is not recorded (till lines carry no batch).",
    where=[eq(c(FD+".sku"), "MILK-TONED-500ML")], order_by=ob("delivery_ts"), limit=200),
  P(POS, [S("day", fn("day", c(POS+".bill_ts"))), S("units_sold", agg("sum", c(POS+".qty")))], K,
    "Till units of MILK-TONED-500ML per day, to set beside deliveries; no batch link exists.",
    where=[eq(c(POS+".sku_scanned"), "MILK-TONED-500ML")], group_by=[fn("day", c(POS+".bill_ts"))], order_by=ob("day"), limit=200))

pl["Q112"] = P(SA, [S("audit_hour", fn("hour", c(SA+".audit_ts"))), S("empty_audits", agg("count"))], K,
  "Empty-shelf audit rows in June by hour of audit; audits are only 11:00 snapshots, so shifts and stockouts by shift are not recorded.",
  where=[eq(c(SA+".status"), "empty"), june_t(SA+".audit_ts")], group_by=[fn("hour", c(SA+".audit_ts"))])

pl["Q113"] = {"cannot": "No record holds the store's aisle or shelf bay for any product; products.dc_slot is a warehouse slot, not a place in Store 014."}

pl["Q114"] = P(FC, [S("sku", c(FC+".sku")), S("avg_forecast_units_per_day", agg("avg", c(FC+".forecast_units_per_day"))),
                    S("avg_reorder_point", agg("avg", c(FC+".reorder_point"))), S("avg_sigma", agg("avg", c(FC+".sigma"))),
                    S("rop_days_of_forecast", agg("avg", op("/", c(FC+".reorder_point"), c(FC+".forecast_units_per_day"))))], K,
  "Reorder point expressed in days of forecast per product; the formula and the lead time behind it are not recorded, so the safety-stock part cannot be separated exactly.",
  where=[june_d(FC+".date"), cmp(">", c(FC+".forecast_units_per_day"), 0)], group_by=[c(FC+".sku")])

pl["Q115"] = {"cannot": "No record holds temperatures or cold-chain checks in transit; fresh deliveries record only time, route, units, crates and use-by date."}

pl["Q117"] = P(SH, [S("shipments_arrived", agg("count"))], Sc, "Shipments from the warehouse with an arrival time in June 2026.",
  where=[june_t(SH+".arrived_ts"), notnull(c(SH+".arrived_ts"))])
pl["Q118"] = P(SO, [S("distinct_orders", agg("count_distinct", c(SO+".order_id")))], Sc, "Distinct store order ids created in June 2026.",
  where=[june_t(SO+".created_ts")])
pl["Q120"] = P(SH, [S("pallets", agg("sum", c(SH+".pallets"))), S("shipments", agg("count"))], Sc, "Pallets on the shipments that arrived in June 2026.",
  where=[june_t(SH+".arrived_ts")])
pl["Q121"] = P(SO, [S("units_ordered", agg("sum", c(SO+".units")))], Sc, "Units on store order lines created in June 2026.",
  where=[june_t(SO+".created_ts")])

pl["Q123"] = P(SH, [S("shipment_id", c(SH+".shipment_id")), S("dispatched_ts", c(SH+".dispatched_ts")), S("slot_start", c(SH+".slot_start")),
                    S("slot_end", c(SH+".slot_end")), S("arrived_ts", c(SH+".arrived_ts")), S("vehicle", c(SH+".vehicle"))], K,
  "Shipments arriving 11-13 June (around 12 June) with their slots, to check whether it was late at all; no record holds why a truck is late.",
  where=[btw(c(SH+".arrived_ts"), "2026-06-11", "2026-06-13T23:59")], order_by=ob("arrived_ts"))

pl["Q124"] = M(
  P(SH, [S("shipments_not_arrived", agg("count"))], K,
    "June shipments with a delivery slot but no arrival time; a shipment that was due but never created is not recorded.",
    where=[btw(c(SH+".slot_start"), *JUNE_T), isnull(c(SH+".arrived_ts"))]),
  P(SO, [S("order_lines_without_notice", agg("count")), S("orders", agg("count_distinct", c(SO+".order_id")))], K,
    "June store order lines with no shipping-notice line (order_id and sku), i.e. ordered but never shipped.",
    joins=[J(SN, [[c(SO+".order_id"), c(SN+".order_id")], [c(SO+".sku"), c(SN+".sku")]], "left")],
    where=[june_t(SO+".created_ts"), isnull(c(SN+".order_id"))]))

pl["Q125"] = P(SH, [S("late_shipments", agg("count"))], K,
  "June shipments that arrived after slot_end; the cause (traffic or other) is not recorded.",
  where=[june_t(SH+".arrived_ts"), cmp(">", c(SH+".arrived_ts"), c(SH+".slot_end"))])

pl["Q126"] = P(SH, [S("dispatched_before_0500", agg("count"))], Sc, "June shipments with dispatched_ts hour before 05:00.",
  where=[june_t(SH+".dispatched_ts"), cmp("<", fn("hour", c(SH+".dispatched_ts")), 5)])
pl["Q127"] = P(GR, [S("receipt_lines", agg("count"))], Sc, "Goods-receipt lines in June booked to ATTA-WW-5KG (5 kg atta).",
  where=[eq(c(GR+".sku_booked"), "ATTA-WW-5KG"), june_t(GR+".received_ts")])
pl["Q128"] = P(SH, [S("shipment_id", c(SH+".shipment_id")), S("pallets", c(SH+".pallets"))], Sc, "Pallet count recorded on shipment SHP-260601.",
  where=[eq(c(SH+".shipment_id"), "SHP-260601")])
pl["Q129"] = P(SN, [S("units", agg("sum", c(SN+".units"))), S("lines", agg("count"))], Sc,
  "Units on all shipping-notice lines; the table covers June 2026 (1-30 June).")

pl["Q130"] = M(
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("pallets_on_truck", c(SH+".pallets"))], K,
    "Pallets per June shipment as dispatched; unloading is not recorded, so this is set beside the pallets scanned at receipt.",
    where=[june_t(SH+".arrived_ts")], order_by=ob("shipment_id"), limit=200),
  P(GR, [S("shipment_id", c(GR+".shipment_id")), S("pallets_received", agg("count_distinct", c(GR+".sscc")))], K,
    "Distinct pallet labels (SSCC) scanned at receipt per shipment in June; a pallet left on the truck is an absent event, only inferable from the gap.",
    where=[june_t(GR+".received_ts")], group_by=[c(GR+".shipment_id")], order_by=ob("shipment_id"), limit=200))

pl["Q131"] = M(
  P(SH, [S("on_time_shipments", agg("count"))], K,
    "June shipments on time by the records (arrived_ts within slot_start to slot_end); drivers' own accounts are not recorded.",
    where=[june_t(SH+".arrived_ts"), on_time]),
  P(SH, [S("shipments", agg("count"))], K, "All June shipments with an arrival.", where=[june_t(SH+".arrived_ts")]))

pl["Q132"] = P(FD, [S("crates", agg("sum", c(FD+".crates")))], Sc, "Crates on route R-12 fresh deliveries in June 2026.",
  where=[eq(c(FD+".route"), "R-12"), june_t(FD+".delivery_ts")])

pl["Q133"] = M(
  P(FD, [S("units_delivered", agg("sum", c(FD+".units"))), S("deliveries", agg("count"))], K,
    "Curd units delivered on route R-07 in June; what was due but not delivered is not recorded (no DSD order exists in the records).",
    where=[eq(c(FD+".sku"), "CURD-500G"), eq(c(FD+".route"), "R-07"), june_t(FD+".delivery_ts")]),
  P(SA, [S("status", c(SA+".status")), S("audits", agg("count"))], K,
    "Shelf audits of curd in June by status, evidence of shortage at 11:00 only.",
    where=[eq(c(SA+".sku"), "CURD-500G"), june_t(SA+".audit_ts")], group_by=[c(SA+".status")]))

pl["Q134"] = M(
  P(SH, [S("shipments_arrived", agg("count"))], O, "Shipments with an arrival in June 2026.", where=[june_t(SH+".arrived_ts")]),
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("vehicle", c(SH+".vehicle")), S("slot_end", c(SH+".slot_end")), S("arrived_ts", c(SH+".arrived_ts")),
         S("hours_after_slot_end", fn2("hours_between", c(SH+".slot_end"), c(SH+".arrived_ts")))], O,
    "Most delayed June shipments (hours from slot_end to arrival) with the vehicle id; drivers are not recorded, only vehicles.",
    where=[june_t(SH+".arrived_ts")], order_by=ob("hours_after_slot_end", "desc"), limit=5))

pl["Q135"] = P(PAL, [S("notice_kg", agg("sum", c(PAL+".notice_kg"))), S("pallets", agg("count"))], Sc,
  "Total notice weight on the pallet records (table covers June 2026); these are notice weights, pallets were not weighed.")
pl["Q136"] = P(FD, [S("curd_units", agg("sum", c(FD+".units")))], Sc, "Units of CURD-500G delivered on fresh routes in June 2026.",
  where=[eq(c(FD+".sku"), "CURD-500G"), june_t(FD+".delivery_ts")])
pl["Q137"] = M(
  P(SH, [S("arrived_in_slot", agg("count"))], Sc, "June shipments whose arrived_ts falls between their slot_start and slot_end.",
    where=[june_t(SH+".arrived_ts"), on_time]),
  P(SH, [S("shipments", agg("count"))], Sc, "All June shipments with an arrival.", where=[june_t(SH+".arrived_ts")]))
pl["Q138"] = M(
  P(PAL, [S("weight_check", c(PAL+".weight_check")), S("pallets", agg("count"))], Sc,
    "June pallets by dispatch weight-check status.", group_by=[c(PAL+".weight_check")]),
  P(GR, [S("receipt_method", c(GR+".receipt_method")), S("receipt_lines", agg("count"))], Sc,
    "June receipt lines by receipt method (pallet-label scan vs any case scan).", where=[june_t(GR+".received_ts")], group_by=[c(GR+".receipt_method")]))

pl["Q139"] = P(SO, [S("cases_ordered", agg("sum", c(SO+".cases"))), S("cases_on_notices", agg("sum", c(SN+".cases"))),
                    S("fill_rate", op("/", agg("sum", c(SN+".cases")), agg("sum", c(SO+".cases"))))], O,
  "Fill rate (in full, by cases) for June store orders: notice-line cases for those orders (joined on order_id and sku) over cases ordered.",
  joins=[J(SN, [[c(SO+".order_id"), c(SN+".order_id")], [c(SO+".sku"), c(SN+".sku")]], "left")], where=[june_t(SO+".created_ts")])

pick_ship_join = [J(SH, [[c(PC+".shipment_id"), c(SH+".shipment_id")]])]
pl["Q140"] = M(
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("slot_start", c(SH+".slot_start")), S("slot_end", c(SH+".slot_end")), S("arrived_ts", c(SH+".arrived_ts"))], O,
    "On time (OTIF per delivery): the 22 June shipment's arrival against its slot.", where=[day_is(SH+".arrived_ts", "2026-06-22")]),
  P(PC, [S("sku", c(PC+".sku")), S("line", c(PC+".line")), S("cases_ordered", c(PC+".cases_ordered")), S("cases_confirmed", c(PC+".cases_confirmed")),
         S("confirmed_by", c(PC+".confirmed_by"))], O,
    "In full (OTIF per delivery): pick lines of the 22 June shipment, in full only if every line has cases_confirmed = cases_ordered; picks are confirmed by slot label, not by case.",
    joins=pick_ship_join, where=[day_is(SH+".arrived_ts", "2026-06-22")], order_by=ob("line"), limit=200),
  P(DA, [S("adjusted_ts", c(DA+".adjusted_ts")), S("sku", c(DA+".sku")), S("slot", c(DA+".slot")), S("reason", c(DA+".reason")),
         S("cases", c(DA+".cases")), S("units", c(DA+".units"))], Sc,
    "Warehouse stock adjustments 23-25 June that can contradict the pick confirmations for that truck.", order_by=ob("adjusted_ts")))

otif_shipments = P(PC, [S("shipment_id", c(PC+".shipment_id")), S("lines", agg("count")),
                        S("min_confirmed_minus_ordered", agg("min", op("-", c(PC+".cases_confirmed"), c(PC+".cases_ordered"))))], O,
  "OTIF per delivery: June shipments that arrived within their slot and whose every pick line has cases_confirmed = cases_ordered (row count = OTIF deliveries).",
  joins=pick_ship_join, where=[june_t(SH+".arrived_ts"), on_time], group_by=[c(PC+".shipment_id")],
  having=[cmp(">=", {"ref": "min_confirmed_minus_ordered"}, 0)], limit=200)
total_ship = P(SH, [S("deliveries", agg("count"))], O, "All June deliveries (OTIF denominator).", where=[june_t(SH+".arrived_ts")])
ontime_ship = P(SH, [S("on_time_deliveries", agg("count"))], O, "June deliveries on time (arrived within slot).", where=[june_t(SH+".arrived_ts"), on_time])
short_ship = P(PC, [S("shipments_with_short_line", agg("count_distinct", c(PC+".shipment_id")))], O,
  "June shipments with at least one pick line where cases_confirmed < cases_ordered (not in full).", where=[june_t(PC+".pick_ts"), cmp("<", c(PC+".cases_confirmed"), c(PC+".cases_ordered"))])
pl["Q141"] = M(otif_shipments, total_ship, ontime_ship, short_ship)
pl["Q145"] = M(otif_shipments, total_ship, ontime_ship, short_ship)

pl["Q142"] = M(
  P(PC, [S("shipment_id", c(PC+".shipment_id")), S("order_id", c(PC+".order_id")), S("line", c(PC+".line")), S("sku", c(PC+".sku")),
         S("slot", c(PC+".slot")), S("cases_ordered", c(PC+".cases_ordered")), S("cases_confirmed", c(PC+".cases_confirmed"))], Sc,
    "June pick lines confirmed short (cases_confirmed < cases_ordered) with shipment and line; this table holds no pallet label.",
    where=[cmp("<", c(PC+".cases_confirmed"), c(PC+".cases_ordered"))], limit=200),
  P(DA, [S("adjusted_ts", c(DA+".adjusted_ts")), S("sku", c(DA+".sku")), S("slot", c(DA+".slot")), S("reason", c(DA+".reason")),
         S("cases", c(DA+".cases")), S("units", c(DA+".units")), S("value_at_cost_inr", c(DA+".value_at_cost_inr"))], Sc,
    "Warehouse stock corrections (23-25 June) that point to a picking error by sku and slot.", order_by=ob("adjusted_ts")))

pl["Q143"] = P(PAL, [S("sscc", c(PAL+".sscc")), S("cases", c(PAL+".cases")), S("notice_kg", c(PAL+".notice_kg")), S("weight_check", c(PAL+".weight_check"))], O,
  "Pallets on the shipment that arrived 22 June with their dispatch weight-check status, to check whether any pallet was weighed at all.",
  joins=[J(SH, [[c(PAL+".shipment_id"), c(SH+".shipment_id")]])], where=[day_is(SH+".arrived_ts", "2026-06-22")])

pl["Q144"] = M(
  P(PAL, [S("weight_check", c(PAL+".weight_check")), S("pallets", agg("count"))], K,
    "How many June pallets are weighed today; the future effect of weighing or case scanning is not recorded and cannot be measured.", group_by=[c(PAL+".weight_check")]),
  P(DA, [S("sku", c(DA+".sku")), S("slot", c(DA+".slot")), S("reason", c(DA+".reason")), S("cases", c(DA+".cases")), S("adjusted_ts", c(DA+".adjusted_ts"))], K,
    "Warehouse corrections that the current scorecard did not catch (errors a weight or case check could reveal).", order_by=ob("adjusted_ts")),
  short_ship | {"layer": K}, total_ship | {"layer": K})

pl["Q146"] = P(SN, [S("order_id", c(SN+".order_id")), S("sku", c(SN+".sku")), S("shipment_id", c(SN+".shipment_id"))], O,
  "Order ids on June shipping-notice lines (shipments arriving in June) with no matching store order id.",
  joins=[J(SO, [[c(SN+".order_id"), c(SO+".order_id")]], "left"), J(SH, [[c(SN+".shipment_id"), c(SH+".shipment_id")]], "left")],
  where=[isnull(c(SO+".order_id")), OR(june_t(SH+".arrived_ts"), isnull(c(SH+".arrived_ts")))], order_by=ob("order_id"), limit=200)

pl["Q147"] = {"cannot": "At the schema layer one table cannot answer it: the tare needs pallets, shipping-notice lines and products joined with arithmetic, and case_kg already includes packaging."}

pl["Q148"] = M(
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("slot_start", c(SH+".slot_start")), S("arrived_ts", c(SH+".arrived_ts")),
         S("minutes_early_hours", fn2("hours_between", c(SH+".arrived_ts"), c(SH+".slot_start")))], O,
    "June shipments that arrived before slot_start (early), with hours early.",
    where=[june_t(SH+".arrived_ts"), cmp("<", c(SH+".arrived_ts"), c(SH+".slot_start"))], order_by=ob("shipment_id"), limit=200),
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("slot_end", c(SH+".slot_end")), S("arrived_ts", c(SH+".arrived_ts")),
         S("hours_late", fn2("hours_between", c(SH+".slot_end"), c(SH+".arrived_ts")))], O,
    "June shipments that arrived after slot_end (late), with hours late.",
    where=[june_t(SH+".arrived_ts"), cmp(">", c(SH+".arrived_ts"), c(SH+".slot_end"))], order_by=ob("shipment_id"), limit=200))

pl["Q149"] = P(PR, [S("sku", c(PR+".sku")), S("name", c(PR+".name")), S("dc_slot", c(PR+".dc_slot"))], Sc,
  "Products whose warehouse slot is A-07-02 or A-07-04 (same aisle and bay as A-07-03, position one either side), with A-07-03 itself for reference.",
  where=[IN(c(PR+".dc_slot"), ["A-07-02", "A-07-03", "A-07-04"])], order_by=ob("dc_slot"))

short_pc = cmp("<", c(PC+".cases_confirmed"), c(PC+".cases_ordered"))
pl["Q150"] = M(
  P(PC, [S("short_pick_lines", agg("count"))], Sc, "Pick confirmations with cases_confirmed below cases_ordered.", where=[short_pc]),
  P(PC, [S("sku", c(PC+".sku")), S("short_lines", agg("count"))], Sc, "Short-picked SKUs with the number of short lines.", where=[short_pc], group_by=[c(PC+".sku")]))

pl["Q151"] = P(FD, [S("sku", c(FD+".sku")), S("avg_days_shelf_life", agg("avg", fn2("days_between", fn("day", c(FD+".delivery_ts")), c(FD+".use_by")))),
                    S("min_days", agg("min", fn2("days_between", fn("day", c(FD+".delivery_ts")), c(FD+".use_by")))),
                    S("max_days", agg("max", fn2("days_between", fn("day", c(FD+".delivery_ts")), c(FD+".use_by")))), S("deliveries", agg("count"))], O,
  "Days from delivery date to use-by date for milk, curd and bread fresh deliveries.",
  where=[IN(c(FD+".sku"), FRESH)], group_by=[c(FD+".sku")])

pl["Q152"] = P(SN, [S("sscc", c(SN+".sscc")), S("skus", agg("count_distinct", c(SN+".sku")))], Sc,
  "Pallet labels (SSCC) on shipping-notice lines carrying more than one SKU (row count = number of such pallets).",
  group_by=[c(SN+".sscc")], having=[cmp(">", {"ref": "skus"}, 1)], limit=200)

pl["Q153"] = P(SO, [S("avg_lead_time_hours", agg("avg", fn2("hours_between", c(SO+".created_ts"), c(GR+".received_ts")))),
                    S("min_hours", agg("min", fn2("hours_between", c(SO+".created_ts"), c(GR+".received_ts")))),
                    S("max_hours", agg("max", fn2("hours_between", c(SO+".created_ts"), c(GR+".received_ts")))), S("order_lines", agg("count"))], O,
  "Order-to-receipt lead time: June store order lines joined to their notice lines (order_id, sku) and the receipt of that pallet line (shipment_id, sscc, sku).",
  joins=[J(SN, [[c(SO+".order_id"), c(SN+".order_id")], [c(SO+".sku"), c(SN+".sku")]]),
         J(GR, [[c(SN+".shipment_id"), c(GR+".shipment_id")], [c(SN+".sscc"), c(GR+".sscc")], [c(SN+".sku"), c(GR+".sku_booked")]])],
  where=[june_t(SO+".created_ts")])

pl["Q154"] = M(
  P(GR, [S("receipt_method", c(GR+".receipt_method")), S("lines", agg("count"))], Sc,
    "June receipt lines by method: all booked by pallet-label scan against the notice, so booked units copy the notice rather than observe the cases.",
    where=[june_t(GR+".received_ts")], group_by=[c(GR+".receipt_method")]),
  P(GR, [S("lines_where_notice_equals_booked", agg("count"))], Sc, "June receipt lines where asn_units = units_booked and asn_sku = sku_booked (checks the 70-line premise).",
    where=[june_t(GR+".received_ts"), eq(c(GR+".asn_units"), c(GR+".units_booked")), eq(c(GR+".asn_sku"), c(GR+".sku_booked"))]))

pl["Q155"] = P(PAL, [S("sscc", c(PAL+".sscc")), S("cases", c(PAL+".cases")), S("notice_kg", c(PAL+".notice_kg")), S("weight_check", c(PAL+".weight_check"))], K,
  "Pallets on the 22 June shipment with their notice weights and weight-check status; notice_kg is the notice's stated weight, no actual weight is recorded, so an underweight pallet cannot be identified from it.",
  joins=[J(SH, [[c(PAL+".shipment_id"), c(SH+".shipment_id")]])], where=[day_is(SH+".arrived_ts", "2026-06-22")])

pl["Q156"] = P(PC, [S("confirmed_by", c(PC+".confirmed_by")), S("confirmations", agg("count"))], Sc,
  "June pick confirmations by confirmation method (to check whether any were by case barcode scan).",
  where=[june_t(PC+".pick_ts")], group_by=[c(PC+".confirmed_by")])

pl["Q157"] = M(
  P(PC, [S("line", c(PC+".line")), S("cases_ordered", c(PC+".cases_ordered")), S("cases_confirmed", c(PC+".cases_confirmed")), S("slot", c(PC+".slot")),
         S("confirmed_by", c(PC+".confirmed_by"))], K,
    "Pick confirmations of ATTA-WW-1KG for the 22 June shipment; confirmations are slot-label scans, so what was physically loaded is not recorded.",
    joins=pick_ship_join, where=[eq(c(PC+".sku"), "ATTA-WW-1KG"), day_is(SH+".arrived_ts", "2026-06-22")]),
  P(DA, [S("adjusted_ts", c(DA+".adjusted_ts")), S("sku", c(DA+".sku")), S("slot", c(DA+".slot")), S("reason", c(DA+".reason")), S("cases", c(DA+".cases"))], K,
    "Warehouse corrections on the atta slots after 22 June that can contradict those confirmations.",
    where=[IN(c(DA+".sku"), ["ATTA-WW-1KG", "ATTA-WW-5KG"])], order_by=ob("adjusted_ts")))

pl["Q158"] = M(
  P(SH, [S("shipment_id", c(SH+".shipment_id")), S("slot_start", c(SH+".slot_start")), S("slot_end", c(SH+".slot_end")), S("arrived_ts", c(SH+".arrived_ts"))], Sc,
    "Checks the premise: SHP-260622's recorded arrival and slot.", where=[eq(c(SH+".shipment_id"), "SHP-260622")]),
  P(GR, [S("received_ts", c(GR+".received_ts")), S("sku_booked", c(GR+".sku_booked")), S("units_booked", c(GR+".units_booked")), S("sscc", c(GR+".sscc"))], Sc,
    "5 kg atta booked in at the back door from SHP-260622; shelf restock time is not recorded.",
    where=[eq(c(GR+".shipment_id"), "SHP-260622"), eq(c(GR+".sku_booked"), "ATTA-WW-5KG")]),
  P(SA, [S("audit_ts", c(SA+".audit_ts")), S("status", c(SA+".status"))], Sc,
    "Shelf audits of ATTA-WW-5KG on 22-23 June (11:00 snapshots; none at 07:00).",
    where=[eq(c(SA+".sku"), "ATTA-WW-5KG"), btw(c(SA+".audit_ts"), "2026-06-22", "2026-06-23T23:59")]))

pl["Q159"] = M(
  P(DA, [S("adjusted_ts", c(DA+".adjusted_ts")), S("sku", c(DA+".sku")), S("reason", c(DA+".reason")), S("cases", c(DA+".cases")), S("units", c(DA+".units"))], K,
    "Warehouse adjustments on slot A-07-04 (23-25 June only); slot stock on 21 June is not recorded.",
    where=[eq(c(DA+".slot"), "A-07-04")], order_by=ob("adjusted_ts")),
  P(PC, [S("sku", c(PC+".sku")), S("picks", agg("count")), S("cases_confirmed", agg("sum", c(PC+".cases_confirmed")))], K,
    "Picks confirmed from slot A-07-04 up to 21 June, by sku.",
    where=[eq(c(PC+".slot"), "A-07-04"), btw(c(PC+".pick_ts"), "2026-06-01", "2026-06-21T23:59")], group_by=[c(PC+".sku")]))

pl["Q160"] = P(FD, [S("delivery_ts", c(FD+".delivery_ts")), S("use_by", c(FD+".use_by")), S("units", c(FD+".units"))], Sc,
  "Fresh-delivery rows (the only use-by dates recorded) for ATTA-WW-5KG on 22 June; atta comes from the warehouse, so no use-by may be recorded.",
  where=[eq(c(FD+".sku"), "ATTA-WW-5KG"), day_is(FD+".delivery_ts", "2026-06-22")])

pl["Q161"] = M(
  P(PAY, [S("bills_with_failed_or_declined_upi", agg("count_distinct", c(PAY+".bill_id")))], K,
    "Bills (stand-in for shoppers) with a declined or failed UPI attempt in June; a shopper who left without paying is not recorded.",
    where=[eq(c(PAY+".tender"), "UPI"), IN(c(PAY+".till_status"), ["declined", "failed", "failed: no response"]), june_t(PAY+".ts")]),
  P(PAY, [S("bills_any_attempt", agg("count_distinct", c(PAY+".bill_id")))], K, "All June bills with any payment attempt.", where=[june_t(PAY+".ts")]),
  P(PAY, [S("bills_with_approved_payment", agg("count_distinct", c(PAY+".bill_id")))], K,
    "June bills with an approved payment; bills with attempts but none approved would be the only recorded trace of walk-outs.",
    where=[june_t(PAY+".ts"), eq(c(PAY+".till_status"), "approved")]))

pl["Q162"] = M(
  P(ST, [S("gross_inr", agg("sum", c(ST+".gross_inr"))), S("mdr_inr", agg("sum", c(ST+".mdr_inr"))), S("net_inr", agg("sum", c(ST+".net_inr")))], K,
    "UPI merchant discount (MDR) paid on June settlements, the only recorded payment cost; card fees and cash handling costs are not recorded.",
    where=[june_d(ST+".settlement_date")]),
  P(PAY, [S("tender", c(PAY+".tender")), S("approved_payments", agg("count")), S("amount_inr", agg("sum", c(PAY+".amount_inr")))], K,
    "Approved June payments by tender, the volume each cost would apply to.",
    where=[eq(c(PAY+".till_status"), "approved"), june_t(PAY+".ts")], group_by=[c(PAY+".tender")]))

pl["Q163"] = M(
  P(CMP, [S("kind", c(CMP+".kind")), S("complaints", agg("count")), S("amount_inr", agg("sum", c(CMP+".amount_inr")))], K,
    "June complaints by kind; the cause inside the till or staff behaviour is not recorded.",
    where=[june_t(CMP+".complaint_ts")], group_by=[c(CMP+".kind")]),
  P(PAY, [S("till_status", c(PAY+".till_status")), S("upi_attempts", agg("count"))], K,
    "June UPI attempts by till status (timeouts are where the till and UPI disagree).",
    where=[eq(c(PAY+".tender"), "UPI"), june_t(PAY+".ts")], group_by=[c(PAY+".till_status")]),
  P(PSP, [S("extra_debits", agg("count")), S("amount_inr", agg("sum", c(PSP+".amount_inr")))], K,
    "Extra debits: provider successes in June whose rrn has no approved till payment.",
    joins=[J(PAY, [[c(PSP+".rrn"), c(PAY+".rrn")]], "left")], where=extra_debit_where()))

pl["Q164"] = M(
  P(CMP, [S("bill_id", c(CMP+".bill_id")), S("complaint_ts", c(CMP+".complaint_ts")), S("amount_inr", c(CMP+".amount_inr")), S("resolution", c(CMP+".resolution"))], K,
    "Bills (no customer identity is recorded) with a 'charged twice' complaint in June; whether those shoppers came back is not recorded.",
    where=[eq(c(CMP+".kind"), "charged twice"), june_t(CMP+".complaint_ts")], order_by=ob("complaint_ts"), limit=200),
  P(PSP, [S("rrn", c(PSP+".rrn")), S("status_ts", c(PSP+".status_ts")), S("amount_inr", c(PSP+".amount_inr")), S("bill_id", c(PAY+".bill_id")),
          S("till_status", c(PAY+".till_status"))], K,
    "Extra debits (provider success with no approved till payment on that rrn) in June: the double charges in the records, by bill not by customer.",
    joins=[J(PAY, [[c(PSP+".rrn"), c(PAY+".rrn")]], "left")], where=extra_debit_where(), order_by=ob("status_ts"), limit=200))

pl["Q165"] = M(
  P(PAY, [S("approved_payments", agg("count")), S("amount_inr", agg("sum", c(PAY+".amount_inr")))], K,
    "June payment volume from approved payments; fraud is not recorded in any table.",
    where=[eq(c(PAY+".till_status"), "approved"), june_t(PAY+".ts")]),
  P(CMP, [S("kind", c(CMP+".kind")), S("complaints", agg("count")), S("amount_inr", agg("sum", c(CMP+".amount_inr")))], K,
    "June debit complaints by kind, the only recorded payment disputes (none is labelled fraud).",
    where=[june_t(CMP+".complaint_ts")], group_by=[c(CMP+".kind")]))

pl["Q166"] = P(PAY, [S("tender", c(PAY+".tender")), S("approved_payments", agg("count")), S("amount_inr", agg("sum", c(PAY+".amount_inr")))], K,
  "Recorded tender mix of approved June payments; why shoppers choose a tender is not recorded.",
  where=[eq(c(PAY+".till_status"), "approved"), june_t(PAY+".ts")], group_by=[c(PAY+".tender")])

pl["Q167"] = P(PAY, [S("cash_payments", agg("count")), S("cash_taken_inr", agg("sum", c(PAY+".amount_inr")))], K,
  "Cash taken at the tills in June from approved cash payments; cash banked and till counts are not recorded, so no reconciliation is possible.",
  where=[eq(c(PAY+".tender"), "cash"), eq(c(PAY+".till_status"), "approved"), june_t(PAY+".ts")])

pl["Q168"] = M(
  P(PSP, [S("status", c(PSP+".status")), S("transactions", agg("count")), S("amount_inr", agg("sum", c(PSP+".amount_inr")))], K,
    "June UPI transactions by provider status (the provider's view); the customer's bank statement is not recorded.",
    where=[june_t(PSP+".initiated_ts")], group_by=[c(PSP+".status")]),
  P(CMP, [S("kind", c(CMP+".kind")), S("resolution", c(CMP+".resolution")), S("complaints", agg("count"))], K,
    "Complaints where a debit happened though the till said failed, the customers' reports of their bank side.",
    where=[june_t(CMP+".complaint_ts")], group_by=[c(CMP+".kind"), c(CMP+".resolution")]))

pl["Q169"] = P(RF, [S("refunds", agg("count"))], Sc, "UPI refunds completed in June 2026.", where=[june_t(RF+".completed_ts")])
pl["Q170"] = P(ST, [S("net_inr", agg("sum", c(ST+".net_inr")))], Sc, "Net UPI settlements with a June 2026 settlement date.", where=[june_d(ST+".settlement_date")])
pl["Q171"] = P(PAY, [S("payment_attempts", agg("count"))], Sc, "Payment attempts at the tills in June 2026.", where=[june_t(PAY+".ts")])

pl["Q172"] = P(PAY, [S("bills_paid_by_upi", agg("count_distinct", c(PAY+".bill_id")))], K,
  "Bills with an approved UPI payment in June, the stand-in for customers; no customer identity is recorded, so repeat customers cannot be separated.",
  where=[eq(c(PAY+".tender"), "UPI"), eq(c(PAY+".till_status"), "approved"), june_t(PAY+".ts")])

pl["Q173"] = P(CMP, [S("bill_id", c(CMP+".bill_id")), S("complaints", agg("count"))], K,
  "Bills with more than one complaint in June; customers are not identified, so the same customer across bills cannot be found.",
  where=[june_t(CMP+".complaint_ts")], group_by=[c(CMP+".bill_id")], having=[cmp(">", {"ref": "complaints"}, 1)], limit=200)

pl["Q174"] = M(
  P(PAY, [S("till_status", c(PAY+".till_status")), S("upi_attempts", agg("count"))], K,
    "June UPI attempts by till status (declined = business decline, failed / no response = technical); the bank, network or customer cause is not recorded.",
    where=[eq(c(PAY+".tender"), "UPI"), june_t(PAY+".ts")], group_by=[c(PAY+".till_status")]),
  P(PSP, [S("status", c(PSP+".status")), S("transactions", agg("count"))], K, "The provider's June statuses for UPI transactions.",
    where=[june_t(PSP+".initiated_ts")], group_by=[c(PSP+".status")]))

pl["Q175"] = M(
  P(PAY, [S("tender", c(PAY+".tender")), S("approved_payments", agg("count")), S("amount_inr", agg("sum", c(PAY+".amount_inr")))], K,
    "Tender mix of approved payments; payments are recorded only for June 2026, so no trend over 2026 is recorded.",
    where=[eq(c(PAY+".till_status"), "approved"), btw(c(PAY+".ts"), "2026-01-01", "2026-12-31T23:59")], group_by=[c(PAY+".tender")]),
  P(PAY, [S("day", fn("day", c(PAY+".ts"))), S("upi_approved", agg("count"))], K, "Approved UPI payments per day within June, the only period recorded.",
    where=[eq(c(PAY+".till_status"), "approved"), eq(c(PAY+".tender"), "UPI"), btw(c(PAY+".ts"), "2026-01-01", "2026-12-31T23:59")],
    group_by=[fn("day", c(PAY+".ts"))], order_by=ob("day"), limit=200))

pl["Q176"] = P(RF, [S("refunds_inr", agg("sum", c(RF+".amount_inr")))], Sc, "Total rupees of UPI refunds completed in June 2026.", where=[june_t(RF+".completed_ts")])
pl["Q177"] = P(PAY, [S("declined_attempts", agg("count"))], Sc, "Payment attempts in June 2026 with till_status declined.",
  where=[eq(c(PAY+".till_status"), "declined"), june_t(PAY+".ts")])
pl["Q178"] = P(PSP, [S("failed_transactions", agg("count"))], Sc, "Provider-report transactions in June 2026 with status failed.",
  where=[eq(c(PSP+".status"), "failed"), june_t(PSP+".initiated_ts")])

pl["Q179"] = P(RF, [S("refunds", agg("count")), S("amount_inr", agg("sum", c(RF+".amount_inr")))], K,
  "UPI refunds recorded in 2026; the refund table covers only 5-26 June, so refunds in other months are not recorded.",
  where=[btw(c(RF+".completed_ts"), "2026-01-01", "2026-12-31T23:59")])

pl["Q180"] = M(
  P(RF, [S("refund_id", c(RF+".refund_id")), S("extra_debit_ts", c(PSP+".status_ts")), S("requested_ts", c(RF+".requested_ts")), S("completed_ts", c(RF+".completed_ts")),
         S("days_from_extra_debit", fn2("days_between", c(PSP+".status_ts"), c(RF+".completed_ts"))),
         S("days_request_to_completion", fn2("days_between", c(RF+".requested_ts"), c(RF+".completed_ts")))], K,
    "Refund wait per June refund on the extra-debit clock (provider status_ts to completed_ts), split into the time before the request and after it; the reason for slower refunds is not recorded.",
    joins=[J(PSP, [[c(RF+".rrn"), c(PSP+".rrn")]])], where=[june_t(RF+".completed_ts")], order_by=ob("days_from_extra_debit", "desc"), limit=200),
  P(RF, [S("refund_id", c(RF+".refund_id")), S("complaint_ts", c(CMP+".complaint_ts")), S("kind", c(CMP+".kind")), S("resolution", c(CMP+".resolution")),
         S("days_complaint_to_refund", fn2("days_between", c(CMP+".complaint_ts"), c(RF+".completed_ts")))], K,
    "The support-view clock (complaint_ts to completed_ts) with complaint kind and resolution path per refund.",
    joins=[J(CMP, [[c(RF+".rrn"), c(CMP+".rrn")]])], where=[june_t(RF+".completed_ts")], order_by=ob("days_complaint_to_refund", "desc"), limit=200))

pl["Q181"] = M(
  P(PAY, [S("bill_id", c(PAY+".bill_id")), S("tenders", agg("count_distinct", c(PAY+".tender")))], K,
    "Bills (stand-in for shoppers) in June whose payment attempts used two or more tenders (row count = such bills).",
    where=[june_t(PAY+".ts")], group_by=[c(PAY+".bill_id")], having=[cmp(">", {"ref": "tenders"}, 1)], limit=200),
  P(PAY, [S("bill_id", c(PAY+".bill_id")), S("approved", agg("count"))], K,
    "Bills with more than one approved payment (a split payment); each June bill should have exactly one.",
    where=[june_t(PAY+".ts"), eq(c(PAY+".till_status"), "approved")], group_by=[c(PAY+".bill_id")], having=[cmp(">", {"ref": "approved"}, 1)], limit=200))

pl["Q182"] = M(
  P(PAY, [S("bills_with_declined_upi", agg("count_distinct", c(PAY+".bill_id")))], Sc,
    "June bills with a declined UPI attempt.", where=[eq(c(PAY+".tender"), "UPI"), eq(c(PAY+".till_status"), "declined"), june_t(PAY+".ts")]),
  P(PAY, [S("bill_id", c(PAY+".bill_id")), S("upi_attempts", agg("count")), S("first_ts", agg("min", c(PAY+".ts"))), S("last_ts", agg("max", c(PAY+".ts")))], Sc,
    "June bills with two or more UPI attempts (a UPI retry), row count = such bills.",
    where=[eq(c(PAY+".tender"), "UPI"), june_t(PAY+".ts")], group_by=[c(PAY+".bill_id")], having=[cmp(">=", {"ref": "upi_attempts"}, 2)], limit=200))

pl["Q183"] = P(PAY, [S("bills_with_upi_attempt", agg("count_distinct", c(PAY+".bill_id")))], Sc, "Distinct June bills with at least one UPI attempt.",
  where=[eq(c(PAY+".tender"), "UPI"), june_t(PAY+".ts")])

pl["Q184"] = M(
  P(PSP, [S("extra_debits_without_complaint", agg("count")), S("amount_inr", agg("sum", c(PSP+".amount_inr")))], K,
    "Extra debits in June (provider success, no approved till payment) with no complaint on that rrn: the recorded trace of complaints not filed; the decision not to complain is not recorded.",
    joins=[J(PAY, [[c(PSP+".rrn"), c(PAY+".rrn")]], "left"), J(CMP, [[c(PSP+".rrn"), c(CMP+".rrn")]], "left")],
    where=extra_debit_where() + [isnull(c(CMP+".rrn"))]),
  P(CMP, [S("complaints", agg("count"))], K, "Complaints filed in June.", where=[june_t(CMP+".complaint_ts")]))

pl["Q185"] = P(ST, [S("settlement_date", c(ST+".settlement_date")), S("upi_credits", c(ST+".upi_credits")), S("gross_inr", c(ST+".gross_inr")),
                    S("mdr_inr", c(ST+".mdr_inr")), S("refunds_inr", c(ST+".refunds_inr")), S("net_inr", c(ST+".net_inr"))], K,
  "Settlements of 8 and 9 June side by side (credits, gross, MDR, refunds deducted, net); this shows which component differs, not why shoppers paid less.",
  where=[btw(c(ST+".settlement_date"), "2026-06-08", "2026-06-09")], order_by=ob("settlement_date"))

pl["Q186"] = P(RF, [S("refund_id", c(RF+".refund_id")), S("amount_inr", c(RF+".amount_inr")), S("completed_ts", c(RF+".completed_ts"))], Sc,
  "Largest single UPI refund completed in June 2026.", where=[june_t(RF+".completed_ts")], order_by=ob("amount_inr", "desc"), limit=1)
pl["Q187"] = P(CMP, [S("charged_twice_complaints", agg("count"))], Sc, "June 2026 complaints of kind 'charged twice'.",
  where=[eq(c(CMP+".kind"), "charged twice"), june_t(CMP+".complaint_ts")])
pl["Q188"] = M(P(PAY, [S("bills_with_2plus_attempts", agg("count_distinct", c(PAY+".bill_id")))], Sc,
  "June bills with a non-approved attempt; since every June bill has exactly one approved payment, these are the bills with two or more attempts.",
  where=[june_t(PAY+".ts"), cmp("!=", c(PAY+".till_status"), "approved")]), P(PAY, [S("bill_id", c(PAY+".bill_id")), S("attempts", agg("count"))], Sc,
  "June bills with two or more payment attempts (row count = number of such bills).",
  where=[june_t(PAY+".ts")], group_by=[c(PAY+".bill_id")], having=[cmp(">=", {"ref": "attempts"}, 2)], limit=200))
pl["Q189"] = P(ST, [S("settlement_days", agg("count_distinct", c(ST+".settlement_date")))], Sc, "Distinct June 2026 days with a UPI settlement.",
  where=[june_d(ST+".settlement_date")])

pl["Q190"] = M(
  P(PAY, [S("till_status", c(PAY+".till_status")), S("upi_attempts", agg("count"))], K,
    "June UPI attempts the till did not complete (failed or no response); a payment started on the phone but never sent to the till is not recorded.",
    where=[eq(c(PAY+".tender"), "UPI"), IN(c(PAY+".till_status"), ["failed", "failed: no response"]), june_t(PAY+".ts")], group_by=[c(PAY+".till_status")]),
  P(PSP, [S("status", c(PSP+".status")), S("transactions", agg("count"))], K, "Provider statuses of June UPI transactions (final outcomes).",
    where=[june_t(PSP+".initiated_ts")], group_by=[c(PSP+".status")]))

pl["Q191"] = P(PAY, [S("till_status", c(PAY+".till_status")), S("attempts", agg("count"))], Sc,
  "June payment attempts with till_status 'failed', shown beside 'failed: no response' (timeouts) separately.",
  where=[IN(c(PAY+".till_status"), ["failed", "failed: no response"]), june_t(PAY+".ts")], group_by=[c(PAY+".till_status")])

pl["Q192"] = P(RF, [S("trigger", c(RF+".trigger")), S("refunds", agg("count")), S("amount_inr", agg("sum", c(RF+".amount_inr")))], K,
  "June UPI refunds by trigger; who approved each refund is not recorded.",
  where=[june_t(RF+".completed_ts")], group_by=[c(RF+".trigger")])

pl["Q193"] = P(ST, [S("settlement_date", c(ST+".settlement_date")), S("net_inr", c(ST+".net_inr"))], Sc,
  "Smallest single-day net UPI settlement in June 2026.", where=[june_d(ST+".settlement_date")], order_by=ob("net_inr"), limit=1)
pl["Q194"] = P(PAY, [S("till_status", c(PAY+".till_status")), S("upi_attempts", agg("count"))], Sc,
  "June UPI attempts that failed at the till, 'failed' and 'failed: no response' (timeouts) shown separately.",
  where=[eq(c(PAY+".tender"), "UPI"), IN(c(PAY+".till_status"), ["failed", "failed: no response"]), june_t(PAY+".ts")], group_by=[c(PAY+".till_status")])
pl["Q195"] = P(PAY, [S("approved_card_attempts", agg("count"))], Sc, "Approved card payment attempts from 15 to 20 June 2026.",
  where=[eq(c(PAY+".tender"), "card"), eq(c(PAY+".till_status"), "approved"), btw(c(PAY+".ts"), "2026-06-15", "2026-06-20T23:59")])

qs = [q["id"] for q in json.load(open("/tmp/moe/s2/q-b2.json"))]
missing = [q for q in qs if q not in pl]
print("missing", missing)
json.dump({q: pl[q] for q in qs if q in pl}, open("/tmp/moe/s2/plans-opus-b2.json", "w"), indent=1)
