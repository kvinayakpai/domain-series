import json
def C(t, c): return {"col": f"{t}.{c}"}
def L(v): return {"lit": v}
def A(a, arg="*"): return {"agg": a, "arg": arg}
def F(f, arg): return {"fn": f, "arg": arg}
def OP(o, a, b): return {"op": o, "args": [a, b]}
def EQ(a, b): return {"op": "=", "args": [a, b if isinstance(b, dict) else L(b)]}
def NE(a, b): return {"op": "!=", "args": [a, b if isinstance(b, dict) else L(b)]}
def GT(a, b): return {"op": ">", "args": [a, b if isinstance(b, dict) else L(b)]}
def LT(a, b): return {"op": "<", "args": [a, b if isinstance(b, dict) else L(b)]}
def LE(a, b): return {"op": "<=", "args": [a, b if isinstance(b, dict) else L(b)]}
def IN(a, vals): return {"op": "in", "arg": a, "values": vals}
def BT(a, lo, hi): return {"op": "between", "arg": a, "low": lo, "high": hi}
def OR(*c): return {"op": "or", "args": list(c)}
def DB(a, b): return {"fn": "days_between", "args": [a, b]}
def S(name, expr): return {"as": name, "expr": expr}
def plan(frm, select, where=None, joins=None, group_by=None, having=None, order_by=None, limit=None, layer="schema", covers=""):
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
def J(table, on, type="inner"): return {"table": table, "type": type, "on": on}
def OB(name, d="asc"): return [{"by": name, "dir": d}]
def multi(*ps): return {"plans": list(ps)}

DS, PL, PAY, SA, WO, IB, FC, SC, GR, PK, DCA, PR, SH, FD, REF, CMP = (
    "daily-sales-june", "pos-lines-may-june", "pos-payments-june", "shelf-audits-june", "write-offs-june",
    "inventory-book-june", "forecasts-june", "stock-counts-june", "goods-receipts-june", "dc-pick-confirmations-june",
    "dc-stock-adjustments-june", "products", "shipments-june", "fresh-deliveries-june", "upi-refunds-june", "customer-complaints-june")
A5, A1, A10 = "ATTA-WW-5KG", "ATTA-WW-1KG", "ATTA-WW-10KG"
ATTA = [A1, A5, A10]
TM, FCM = "MILK-TONED-500ML", "MILK-FC-500ML"
JUNE = ("2026-06-01", "2026-06-30")
def dsj(t="daily-sales-june", c="date", lo="2026-06-01", hi="2026-06-30"): return BT(C(t, c), lo, hi)
def tsj(t, c, lo="2026-06-01", hi="2026-06-30"): return BT(F("day", C(t, c)), lo, hi)
K = "knowledge"; O = "ontology"

def daily_units(sku, lo="2026-06-01", hi="2026-06-30", layer=K, cov=""):
    return plan(DS, [S("date", C(DS, "date")), S("units_sold", C(DS, "units_sold"))],
                where=[EQ(C(DS, "sku"), sku), dsj(lo=lo, hi=hi)], order_by=OB("date"), limit=200, layer=layer, covers=cov)
def sum_units(sku, lo="2026-06-01", hi="2026-06-30", layer="schema", cov=""):
    return plan(DS, [S("units_sold", A("sum", C(DS, "units_sold")))],
                where=[EQ(C(DS, "sku"), sku), dsj(lo=lo, hi=hi)], layer=layer, covers=cov)
def audits(skus, lo="2026-06-01", hi="2026-06-30", status=None, layer=K, cov=""):
    w = [IN(C(SA, "sku"), skus), tsj(SA, "audit_ts", lo, hi)]
    if status: w.append(EQ(C(SA, "status"), status))
    return plan(SA, [S("audit_ts", C(SA, "audit_ts")), S("sku", C(SA, "sku")), S("status", C(SA, "status"))],
                where=w, order_by=OB("audit_ts"), limit=200, layer=layer, covers=cov)
def book(skus, lo, hi, layer=K, cov=""):
    return plan(IB, [S("date", C(IB, "date")), S("sku", C(IB, "sku")), S("book_on_hand_close", C(IB, "book_on_hand_close"))],
                where=[IN(C(IB, "sku"), skus), dsj(IB, "date", lo, hi)], order_by=OB("date"), limit=200, layer=layer, covers=cov)
def approved_june(): return [EQ(C(PAY, "till_status"), "approved"), tsj(PAY, "ts")]

P = {}
P["Q001"] = audits([A5], status="empty", cov="Shoppers who left without buying are not recorded (absent_event; no customer identity); shows the June 11:00 shelf audits that found 5 kg atta empty, the only recorded evidence that shoppers could not find it.")
P["Q002"] = multi(
    daily_units(A5, cov="Lost sales are not recorded (definition: demand is not sales); shows recorded daily June sales of 5 kg atta so zero-sale days can be seen."),
    audits([A5], status="empty", cov="Lost sales are not recorded; shows the June shelf audits that found 5 kg atta empty (11:00 snapshots, not hours)."))
P["Q003"] = multi(
    sum_units(TM, layer=K, cov="True demand is not recorded (demand is not sales); this is recorded June sales of toned milk 500 ml only, a floor not demand."),
    daily_units(TM, cov="Demand is not recorded; daily recorded June sales of toned milk so zero/low days can be seen."),
    audits([TM], status="empty", cov="Demand is not recorded; June shelf audits that found toned milk empty (11:00 snapshots)."))
P["Q004"] = multi(
    audits([TM], status="empty", cov="Substitution is not recorded (no shopper identity, cause not recorded); shows the audits when toned milk was found empty."),
    plan(DS, [S("date", C(DS, "date")), S("sku", C(DS, "sku")), S("units_sold", C(DS, "units_sold"))],
         where=[IN(C(DS, "sku"), [FCM, "CURD-500G"]), dsj()], order_by=OB("date"), limit=200, layer=K,
         covers="Substitution is not recorded; daily June sales of the nearest alternatives (full cream milk, curd) to set against the empty-shelf days; only the eleven followed items are recorded."))
P["Q005"] = plan(PAY, [S("day", F("day", C(PAY, "ts"))), S("bills", A("count_distinct", C(PAY, "bill_id")))],
                 where=approved_june(), group_by=[F("day", C(PAY, "ts"))], order_by=OB("day"), limit=200, layer=K,
                 covers="Visitors are not recorded (shopper_count): a bill is the nearest stand-in; approved-payment bills per day in June (covers 1 to 28 June); visitors who did not buy are not recorded.")
P["Q006"] = multi(
    plan(PAY, [S("till_status", C(PAY, "till_status")), S("attempts", A("count")), S("bills", A("count_distinct", C(PAY, "bill_id")))],
         where=[tsj(PAY, "ts")], group_by=[C(PAY, "till_status")], layer=K,
         covers="Abandoned baskets are not recorded (absent_event); shows June payment attempts and bills by till status - every recorded June bill has one approved payment, so bills with failed attempts were completed, not abandoned."))
P["Q007"] = plan(PAY, [S("bill_id", C(PAY, "bill_id")), S("amount_inr", C(PAY, "amount_inr")), S("ts", C(PAY, "ts"))],
                 where=approved_june(), order_by=OB("amount_inr", "desc"), limit=10, layer=K,
                 covers="No table identifies customers (person_identity); stand-in: the ten highest-value June bills from approved payments (basket_value), not customers.")
P["Q009"] = plan(PL, [S("bill_id", C(PL, "bill_id")), S("items", A("count_distinct", C(PL, "sku_scanned")))],
                 where=[IN(C(PL, "sku_scanned"), [A5, "OIL-SUN-1L", "DAL-TOOR-1KG"])], group_by=[C(PL, "bill_id")],
                 having=[EQ(A("count_distinct", C(PL, "sku_scanned")), 3)], order_by=OB("bill_id"), limit=200, layer=K,
                 covers="No shopper identity (a bill stands in for a shopper); bills (4 May to 28 June) carrying 5 kg atta, sunflower oil and toor dal together - same bill, not same shopper over time.")
P["Q010"] = plan(CMP, [S("kind", C(CMP, "kind")), S("complaints", A("count")), S("amount_inr", A("sum", C(CMP, "amount_inr")))],
                 group_by=[C(CMP, "kind")], layer=K,
                 covers="Customer satisfaction is not recorded; the only recorded customer voice is June complaints about debits (4 to 26 June), counted by kind.")
P["Q011"] = {"cannot": "Snacks are not among the eleven followed products; no record of Store 014 covers a snacks category."}
P["Q012"] = plan(PL, [S("sku", C(PL, "sku_scanned")), S("first_sale", A("min", C(PL, "bill_ts"))), S("last_sale", A("max", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))],
                 group_by=[C(PL, "sku_scanned")], order_by=OB("first_sale", "desc"), limit=20, layer=K,
                 covers="No product launch is recorded (checks the premise): first and last till sale of each followed item 4 May to 28 June; a launch would show as a late first sale. Cannibalisation cause is not recorded.")
P["Q013"] = plan(DS, [S("sku", C(DS, "sku")), S("units", A("sum", C(DS, "units_sold"))), S("revenue_inr", A("sum", C(DS, "revenue_inr")))],
                 where=[dsj()], group_by=[C(DS, "sku")], order_by=OB("revenue_inr", "desc"), limit=20, layer=K,
                 covers="Range decisions need outside facts not recorded (external: products outside the eleven, competitors); shows June units and revenue of the eleven followed items only.")
P["Q015"] = plan(PAY, [S("takings_inr", A("sum", C(PAY, "amount_inr"))), S("bills", A("count_distinct", C(PAY, "bill_id"))), S("days", A("count_distinct", F("day", C(PAY, "ts"))))],
                 where=approved_june(), layer=K,
                 covers="Diwali 2026 sales are in the future and not recorded; the only baseline is June takings from approved payments (1 to 28 June), no festival history.")
P["Q016"] = sum_units(A5, cov="Sum of June daily units sold of 5 kg atta (data covers 1 to 28 June).")
P["Q019"] = multi(
    daily_units(TM, cov="The cause of falls is not recorded (cause); daily June sales of toned milk to show the days it fell."),
    audits([TM], cov="Cause not recorded; June shelf audits of toned milk (on shelf / empty) as evidence beside the sales."),
    book([TM], *JUNE, cov="Cause not recorded; June closing book stock of toned milk (a belief, not the shelf)."))
P["Q022"] = plan(PL, [S("line_amount_inr", A("sum", C(PL, "line_amount"))), S("units", A("sum", C(PL, "qty"))), S("bills", A("count_distinct", C(PL, "bill_id")))],
                 where=[tsj(PL, "bill_ts", "2026-05-01", "2026-05-31")], layer=K,
                 covers="Whole-store May takings are not recorded (no payments before June); stand-in: till lines of the eleven followed items only, from 4 to 31 May.")
P["Q023"] = plan(DS, [S("revenue_inr", A("sum", C(DS, "revenue_inr")))], where=[EQ(C(DS, "sku"), A5), dsj()],
                 covers="Sum of June daily revenue of 5 kg atta (data covers 1 to 28 June).")
P["Q024"] = plan(PL, [S("bills", A("count_distinct", C(PL, "bill_id")))], where=[tsj(PL, "bill_ts", "2026-05-04", "2026-05-31")],
                 covers="Distinct bills on till lines 4 to 31 May; till lines hold only the eleven followed items, so bills without any of them are not counted.")
P["Q026"] = multi(
    plan(PAY, [S("avg_bill_inr", A("avg", C(PAY, "amount_inr"))), S("bills", A("count_distinct", C(PAY, "bill_id")))], where=approved_june(), layer=K,
         covers="June average bill value from approved payments (bill value is a stand-in for what a shopper spent; basket_value); 1 to 28 June."),
    plan(PL, [S("avg_bill_followed_items_inr", OP("/", A("sum", C(PL, "line_amount")), A("count_distinct", C(PL, "bill_id")))), S("bills", A("count_distinct", C(PL, "bill_id")))],
         where=[tsj(PL, "bill_ts", "2026-05-01", "2026-05-31")], layer=K,
         covers="May whole bill values are not recorded (no payments before June); stand-in: average of the eleven followed items' line amounts per bill, 4 to 31 May."))
P["Q027"] = plan(DS, [S("units_sold", A("sum", C(DS, "units_sold")))], where=[dsj()],
                 covers="Sum of June daily units sold over the eleven followed items only (1 to 28 June).")
P["Q028"] = plan(DS, [S("days", A("count"))], where=[EQ(C(DS, "sku"), A5), dsj(), GT(C(DS, "units_sold"), 20)],
                 covers="Count of June days (one row per product per day) with more than 20 bags of 5 kg atta sold.")
P["Q030"] = plan(PAY, [S("bills", A("count_distinct", C(PAY, "bill_id"))), S("days", A("count_distinct", F("day", C(PAY, "ts"))))], where=approved_june(), layer=K,
                 covers="July bills are in the future and not recorded; baseline only: June bills from approved payments over the days recorded (1 to 28 June).")
P["Q031"] = multi(
    plan(PL, [S("units", A("sum", C(PL, "qty"))), S("days_with_sales", A("count_distinct", F("day", C(PL, "bill_ts"))))],
         where=[EQ(C(PL, "sku_scanned"), A5), tsj(PL, "bill_ts", "2026-05-01", "2026-05-31")], layer=K,
         covers="May: 5 kg atta units on till lines, 4 to 31 May (no daily-sales table for May); per-day average = units / 28 days recorded."),
    plan(DS, [S("avg_units_per_day", A("avg", C(DS, "units_sold"))), S("units", A("sum", C(DS, "units_sold"))), S("days", A("count"))],
         where=[EQ(C(DS, "sku"), A5), dsj()], layer=K,
         covers="June: average daily units of 5 kg atta from daily sales, 1 to 28 June. Sales, not demand."))
P["Q032"] = plan(PAY, [S("bills", A("count_distinct", C(PAY, "bill_id")))], where=approved_june(),
                 covers="June bills counted from approved payments (definition: bills and takings), 1 to 28 June.")
P["Q033"] = plan(DS, [S("min_daily_revenue_inr", A("min", C(DS, "revenue_inr")))], where=[EQ(C(DS, "sku"), "SUGAR-1KG"), dsj()],
                 covers="Lowest June daily revenue of 1 kg sugar.")
P["Q034"] = multi(
    sum_units("SUGAR-1KG", cov="June units of sugar 1 kg (1 to 28 June)."),
    daily_units("SUGAR-1KG", "2026-06-15", "2026-06-30", layer="schema", cov="Daily sugar sales for the last two weeks to show the fall; the reason is not recorded in any table."))
P["Q035"] = multi(
    plan(SA, [S("sku", C(SA, "sku")), S("status", C(SA, "status")), S("audits", A("count"))],
         where=[IN(C(SA, "sku"), [TM, FCM]), tsj(SA, "audit_ts")], group_by=[C(SA, "sku"), C(SA, "status")], layer=K,
         covers="Whether to stock more needs demand, which is not recorded; June shelf audits of the two milks by status (on-shelf availability)."),
    plan(WO, [S("sku", C(WO, "sku")), S("reason", C(WO, "reason")), S("units", A("sum", C(WO, "units")))],
         where=[IN(C(WO, "sku"), [TM, FCM]), dsj(WO)], group_by=[C(WO, "sku"), C(WO, "reason")], layer=K,
         covers="June milk write-offs by reason: waste and the empty shelf are one decision (Rule 6)."),
    plan(DS, [S("sku", C(DS, "sku")), S("units", A("sum", C(DS, "units_sold")))],
         where=[IN(C(DS, "sku"), [TM, FCM]), dsj()], group_by=[C(DS, "sku")], layer=K,
         covers="June recorded milk sales (sales, not demand)."))
P["Q036"] = plan(PL, [S("units_per_bill", OP("/", A("sum", C(PL, "qty")), A("count_distinct", C(PL, "bill_id")))),
                      S("lines_per_bill", OP("/", A("count"), A("count_distinct", C(PL, "bill_id")))), S("bills", A("count_distinct", C(PL, "bill_id")))],
                 where=[tsj(PL, "bill_ts", "2026-05-04", "2026-06-28")], layer=K,
                 covers="Full basket size is not recorded: till lines hold only the eleven followed items; average units and lines of those items per bill, 4 May to 28 June.")
P["Q037"] = plan(DS, [S("avg_units_per_day", A("avg", C(DS, "units_sold")))], where=[EQ(C(DS, "sku"), "BREAD-WHITE-400G"), dsj()],
                 covers="Average June daily units of white bread 400 g.")
P["Q038"] = multi(sum_units(A5, cov="June units of 5 kg atta (1 to 28 June)."),
                  sum_units(A5, "2026-06-08", "2026-06-14", cov="Units of 5 kg atta in the week of 8 June (8 to 14 June)."))
def wk(lo, hi, cov):
    return plan(DS, [S("sku", C(DS, "sku")), S("units", A("sum", C(DS, "units_sold")))],
                joins=[J(PR, [[C(DS, "sku"), C(PR, "sku")]])], where=[EQ(C(PR, "flow"), "DC"), dsj(lo=lo, hi=hi)],
                group_by=[C(DS, "sku")], order_by=OB("sku"), layer=O, covers=cov)
P["Q039"] = multi(wk("2026-06-01", "2026-06-07", "Week 1 (1 to 7 June) units per warehouse (flow DC) item, joining daily sales to products on sku."),
                  wk("2026-06-08", "2026-06-14", "Week 2 (8 to 14 June) units per warehouse (flow DC) item; compare with week 1 for drops over half."))
P["Q040"] = multi(
    daily_units(A5, "2026-06-01", "2026-06-14", cov="Cause not recorded; daily sales of 5 kg atta 1 to 14 June to show the fall in the week of 8 June."),
    audits([A5], "2026-06-01", "2026-06-14", cov="Cause not recorded; shelf audits of 5 kg atta 1 to 14 June (the shelf, not the books)."),
    book([A5], "2026-06-01", "2026-06-14", cov="Cause not recorded; closing book stock of 5 kg atta 1 to 14 June (a belief, Rule 1)."))
P["Q041"] = plan(DS, [S("date", C(DS, "date")), S("sku", C(DS, "sku")), S("units_sold", C(DS, "units_sold"))],
                 where=[IN(C(DS, "sku"), [A5, A1]), dsj()], order_by=OB("date"), limit=200, layer=K,
                 covers="Switching by shoppers is not recorded (no shopper identity); daily June sales of 5 kg and 1 kg atta side by side.")
P["Q042"] = multi(daily_units(A5, cov="Demand is not recorded; recorded daily June sales of 5 kg atta (sales, not demand)."),
                  audits([A5], cov="Demand is not recorded; June shelf audits of 5 kg atta - an empty shelf means sales understate demand."))
P["Q043"] = multi(
    daily_units(A5, "2026-06-01", "2026-06-26", cov="Unmet demand is not recorded (lost sales); daily sales of 5 kg atta 1 to 26 June: 23 to 26 June against the earlier days as a labelled baseline for an estimate."),
    audits([A5], "2026-06-23", "2026-06-26", cov="Unmet demand not recorded; shelf audits of 5 kg atta 23 to 26 June."))
P["Q044"] = multi(
    daily_units(A5, "2026-06-01", "2026-06-14", cov="Checks the 59% premise: daily units of 5 kg atta 1 to 14 June (week before against the week of 8 June)."),
    sum_units(A5, "2026-06-08", "2026-06-14", layer=K, cov="Checks the 59% premise: units of 5 kg atta in the week of 8 June (8 to 14 June)."),
    book([A5], "2026-06-08", "2026-06-14", cov="Checks the premise of stock on hand: closing book stock (a belief, not the shelf) 8 to 14 June."),
    audits([A5], "2026-06-08", "2026-06-14", cov="Shelf audits 8 to 14 June; shelf space allocation is not recorded, so how much to reallocate is not answerable from the records."))
P["Q045"] = audits([A5], status="empty", cov="No table records shoppers who walked out (absent_event); the nearest evidence is June shelf audits that found 5 kg atta empty.")
P["Q047"] = multi(
    plan(DS, [S("flow", C(PR, "flow")), S("sku", C(DS, "sku")), S("name", C(PR, "name")), S("revenue_inr", A("sum", C(DS, "revenue_inr")))], joins=[J(PR, [[C(DS, "sku"), C(PR, "sku")]])],
         where=[dsj()], group_by=[C(PR, "flow"), C(DS, "sku"), C(PR, "name")], order_by=OB("flow"), limit=20, layer=O,
         covers="Each product with its flow (DC or DSD) and June revenue (daily sales joined to products on sku)."),
    plan(DS, [S("flow", C(PR, "flow")), S("revenue_inr", A("sum", C(DS, "revenue_inr")))], joins=[J(PR, [[C(DS, "sku"), C(PR, "sku")]])],
         where=[dsj()], group_by=[C(PR, "flow")], layer=O,
         covers="June revenue of the eleven followed items by flow (daily sales joined to products on sku); share = each flow over the total."),
    plan(DS, [S("revenue_inr", A("sum", C(DS, "revenue_inr")))], where=[dsj()], layer=O, covers="Total June revenue of the eleven followed items, the base for the shares."))
P["Q048"] = plan(PL, [S("bill_id", C(PL, "bill_id")), S("items", A("count_distinct", C(PL, "sku_scanned")))], where=[IN(C(PL, "sku_scanned"), [A5, "DAL-TOOR-1KG"])], group_by=[C(PL, "bill_id")],
                 having=[EQ(A("count_distinct", C(PL, "sku_scanned")), 2)], order_by=OB("bill_id"), limit=200,
                 covers="Bills on till lines (4 May to 28 June) holding both 5 kg atta and toor dal; the count is the number of rows.")
P["Q049"] = multi(
    plan(PAY, [S("hour", F("hour", C(PAY, "ts"))), S("avg_bill_inr", A("avg", C(PAY, "amount_inr"))), S("bills", A("count_distinct", C(PAY, "bill_id")))],
         where=approved_june() + [BT(F("hour", C(PAY, "ts")), 7, 21)], group_by=[F("hour", C(PAY, "ts"))], order_by=OB("avg_bill_inr", "desc"), limit=20, layer=K,
         covers="Basket value is a stand-in (basket_value): average approved-payment bill value by hour 07 to 21, June; pos_lines alone holds only eleven items."),
    plan(PL, [S("hour", F("hour", C(PL, "bill_ts"))), S("avg_followed_items_inr", OP("/", A("sum", C(PL, "line_amount")), A("count_distinct", C(PL, "bill_id"))))],
         where=[tsj(PL, "bill_ts"), BT(F("hour", C(PL, "bill_ts")), 7, 21)], group_by=[F("hour", C(PL, "bill_ts"))], order_by=OB("avg_followed_items_inr", "desc"), limit=20, layer=K,
         covers="As asked, from pos_lines: average value of the eleven followed items per bill by hour 07 to 21, June - not the whole basket."))
P["Q050"] = plan(PL, [S("day", F("day", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))],
                 where=[EQ(C(PL, "sku_scanned"), "RICE-SM-5KG"), tsj(PL, "bill_ts", "2026-05-01", "2026-05-31")], group_by=[F("day", C(PL, "bill_ts"))],
                 order_by=OB("day"), limit=40, layer=K,
                 covers="daily_sales has no May rows; daily rice 5 kg units from till lines 4 to 31 May (weekday or weekend follows from each date); days with no sale do not appear.")
P["Q051"] = multi(
    plan(PL, [S("distinct_gtins", A("count_distinct", C(PL, "gtin_scanned")))], layer=O, covers="Distinct scanned GTINs on till lines, 4 May to 28 June."),
    plan(PL, [S("gtin_scanned", C(PL, "gtin_scanned")), S("lines", A("count"))], joins=[J(PR, [[C(PL, "gtin_scanned"), C(PR, "gtin")]], "left")],
         where=[{"op": "is_null", "arg": C(PR, "gtin")}], group_by=[C(PL, "gtin_scanned")], limit=200, layer=O,
         covers="Scanned GTINs with no match in products.gtin (left join on the gtin group); no rows means every one matches."))
P["Q052"] = multi(
    plan(PL, [S("bill_id", C(PL, "bill_id")), S("lines", A("count"))], where=[tsj(PL, "bill_ts")], group_by=[C(PL, "bill_id")],
         order_by=OB("lines", "desc"), limit=5, covers="June bill with most till lines (eleven followed items only)."),
    plan(PL, [S("bill_id", C(PL, "bill_id")), S("amount_inr", A("sum", C(PL, "line_amount")))], where=[tsj(PL, "bill_ts")], group_by=[C(PL, "bill_id")],
         order_by=OB("amount_inr", "desc"), limit=5, covers="June bill with highest total of till-line amounts (eleven followed items only, not the full bill)."))
P["Q053"] = {"cannot": "A day-to-day percentage drop needs each day's row compared with the previous day's row; a single-table plan cannot pair consecutive days."}
P["Q054"] = multi(
    plan(DS, [S("revenue_inr", A("sum", C(DS, "revenue_inr"))), S("units", A("sum", C(DS, "units_sold")))], where=[dsj()], layer=K,
         covers="June from daily_sales (1 to 28 June, eleven followed items); daily_sales has no May rows."),
    plan(PL, [S("line_amount_inr", A("sum", C(PL, "line_amount"))), S("units", A("sum", C(PL, "qty")))], where=[tsj(PL, "bill_ts", "2026-05-01", "2026-05-31")], layer=K,
         covers="May stand-in from till lines, 4 to 31 May, eleven followed items only; whole-store May sales not recorded."),
    plan(PL, [S("line_amount_inr", A("sum", C(PL, "line_amount"))), S("units", A("sum", C(PL, "qty")))], where=[tsj(PL, "bill_ts")], layer=K,
         covers="June from till lines for a like-for-like comparison with May."))
P["Q055"] = plan(DS, [S("units_sold", A("sum", C(DS, "units_sold"))), S("days_recorded", A("count_distinct", C(DS, "date")))],
                 where=[EQ(C(DS, "sku"), A5), dsj()], covers="5 kg atta units over June; checks the 30-day premise: data covers only 1 to 28 June.")
P["Q056"] = plan(PL, [S("sku", C(PL, "sku_scanned")), S("name", C(PR, "name")), S("revenue_inr", A("sum", C(PL, "line_amount")))],
                 joins=[J(PR, [[C(PL, "sku_scanned"), C(PR, "sku")]])], group_by=[C(PL, "sku_scanned"), C(PR, "name")], order_by=OB("revenue_inr", "desc"), limit=20, layer=O,
                 covers="Revenue by product on till lines (4 May to 28 June), joined on the sku code, not on name (Rule 7).")
P["Q057"] = plan(REF, [S("refunds", A("count")), S("amount_inr", A("sum", C(REF, "amount_inr")))], where=[tsj(REF, "requested_ts")], layer=K,
                 covers="Product returns are not recorded; the only refunds are UPI refunds for extra debits (June), with no products, so dal returns are not answerable.")
P["Q058"] = plan(PAY, [S("takings_inr", A("sum", C(PAY, "amount_inr")))], where=approved_june(),
                 covers="June takings from approved payments (definition: bills and takings), 1 to 28 June.")
P["Q059"] = audits([A5], cov="Hours off the shelf are not recorded (shelf_hours); June 11:00 shelf audits of 5 kg atta, twice a week.")
P["Q060"] = multi(
    plan(SC, [S("sku", C(SC, "sku")), S("trigger", C(SC, "trigger")), S("counts", A("count")), S("net_adjustment_packs", A("sum", C(SC, "adjustment")))],
         where=[tsj(SC, "count_ts")], group_by=[C(SC, "sku"), C(SC, "trigger")], limit=200, layer=K,
         covers="Theft versus miscount is not recorded (cause); store count corrections in June by product."),
    plan(DCA, [S("sku", C(DCA, "sku")), S("reason", C(DCA, "reason")), S("units", A("sum", C(DCA, "units"))), S("value_at_cost_inr", A("sum", C(DCA, "value_at_cost_inr")))],
         group_by=[C(DCA, "sku"), C(DCA, "reason")], limit=200, layer=K,
         covers="Warehouse corrections 23 to 25 June with recorded reasons; mirror-image corrections may be one miscount (Rule 5)."))
P["Q061"] = multi(
    plan(GR, [S("received_ts", C(GR, "received_ts")), S("shipment_id", C(GR, "shipment_id")), S("units_booked", C(GR, "units_booked"))],
         where=[EQ(C(GR, "sku_booked"), A5), tsj(GR, "received_ts")], order_by=OB("received_ts"), limit=200, layer=K,
         covers="Shelf restock times are not recorded (restock_times); only back-door receipts of 5 kg atta in June."),
    audits([A5], cov="Restock not recorded; June shelf audits of 5 kg atta."))
P["Q062"] = multi(
    plan(FC, [S("forecast_units", A("sum", C(FC, "forecast_units_per_day")))], where=[EQ(C(FC, "sku"), A5), dsj(FC)], layer=K,
         covers="Demand is not recorded (forecast_vs_demand); June forecast total for 5 kg atta."),
    sum_units(A5, layer=K, cov="Recorded June sales of 5 kg atta - the forecast can be scored only against sales, not demand."))
P["Q063"] = plan(WO, [S("lines", A("count"))], where=[EQ(C(WO, "reason"), "expired"), dsj(WO)], covers="June write-off rows with reason expired.")
P["Q064"] = plan(WO, [S("units", A("sum", C(WO, "units")))], where=[EQ(C(WO, "reason"), "expired"), dsj(WO)], covers="June units written off as expired.")
P["Q065"] = plan(SA, [S("rows", A("count"))], where=[EQ(C(SA, "status"), "empty"), tsj(SA, "audit_ts")], covers="June shelf-audit rows with status empty.")
P["Q066"] = plan(WO, [S("date", C(WO, "date")), S("sku", C(WO, "sku")), S("units", C(WO, "units"))], where=[EQ(C(WO, "reason"), "damaged"), dsj(WO)],
                 order_by=OB("date"), limit=200, layer=K, covers="The cause of damage is not recorded (cause); June damaged write-offs, reason only 'damaged'.")
P["Q067"] = plan(FC, [S("method", C(FC, "method")), S("rows", A("count"))], group_by=[C(FC, "method")], layer=K,
                 covers="Why the method was chosen is not recorded (cause); only the method recorded on forecast rows.")
P["Q069"] = multi(
    book([A5], "2026-06-09", "2026-06-10", cov="Shelf units at 3 pm are not recorded; closing book stock of 5 kg atta on 9 and 10 June (a belief, not the shelf)."),
    plan(PL, [S("hour", F("hour", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))],
         where=[EQ(C(PL, "sku_scanned"), A5), tsj(PL, "bill_ts", "2026-06-10", "2026-06-10")], group_by=[F("hour", C(PL, "bill_ts"))], order_by=OB("hour"), limit=30, layer=K,
         covers="Till sales of 5 kg atta by hour on 10 June."),
    audits([A5], "2026-06-08", "2026-06-12", cov="Nearest shelf audits (11:00, Tue and Fri) around 10 June; no audit at 3 pm."))
P["Q070"] = plan(SC, [S("counts", A("count"))], where=[EQ(C(SC, "trigger"), "manager request after complaints"), tsj(SC, "count_ts")],
                 covers="June stock counts triggered by manager request after complaints.")
P["Q071"] = plan(WO, [S("days", A("count_distinct", C(WO, "date")))], where=[dsj(WO)], covers="Distinct June days with at least one write-off.")
P["Q073"] = multi(
    plan(WO, [S("date", C(WO, "date")), S("units", C(WO, "units"))], where=[EQ(C(WO, "sku"), "CURD-500G"), EQ(C(WO, "reason"), "expired"), dsj(WO)],
         order_by=OB("date"), limit=200, layer=K, covers="Cause not recorded (no fridge temperature, no cause); curd expiry write-offs in June."),
    plan(FD, [S("delivery_ts", C(FD, "delivery_ts")), S("units", C(FD, "units")), S("use_by", C(FD, "use_by"))], where=[EQ(C(FD, "sku"), "CURD-500G"), tsj(FD, "delivery_ts")],
         order_by=OB("delivery_ts"), limit=200, layer=K, covers="Curd deliveries and use-by dates in June (ordering evidence)."),
    daily_units("CURD-500G", cov="Daily curd sales in June (sales-pace evidence); fridge temperature is not recorded."))
P["Q074"] = multi(
    plan(WO, [S("reason", C(WO, "reason")), S("units", A("sum", C(WO, "units")))], where=[dsj(WO)], group_by=[C(WO, "reason")], layer=K,
         covers="Damage and expiry write-offs in June by reason."),
    plan(SC, [S("net_adjustment_packs", A("sum", C(SC, "adjustment"))), S("counts", A("count"))], where=[tsj(SC, "count_ts")], layer=K,
         covers="Theft and counting errors are not separated in any record (cause); June count corrections together."))
P["Q075"] = plan(WO, [S("products", A("count_distinct", C(WO, "sku")))], where=[dsj(WO)], covers="Distinct products written off in June.")
P["Q076"] = plan(SC, [S("counts", A("count"))], where=[NE(C(SC, "adjustment"), 0), tsj(SC, "count_ts")], covers="June stock counts with a non-zero adjustment (book differed from counted).")
P["Q077"] = plan(SA, [S("empty_rows", A("count"))], where=[EQ(C(SA, "status"), "empty")], layer=K,
                 covers="Whether a product was hidden is not recorded (absent_event); only the count of audit rows marked empty.")
P["Q078"] = plan(SA, [S("days_empty", A("count_distinct", F("day", C(SA, "audit_ts"))))], where=[EQ(C(SA, "sku"), A5), EQ(C(SA, "status"), "empty"), tsj(SA, "audit_ts")], layer=K,
                 covers="Audits are 11:00 snapshots twice a week (shelf_hours): June audit days that found 5 kg atta empty; unaudited days are not recorded.")
P["Q079"] = plan(SA, [S("products", A("count_distinct", C(SA, "sku")))], where=[EQ(C(SA, "status"), "empty"), tsj(SA, "audit_ts")], covers="Distinct products with an empty audit row in June.")
P["Q080"] = plan(WO, [S("reason", C(WO, "reason")), S("sku", C(WO, "sku")), S("date", C(WO, "date")), S("units", C(WO, "units"))], where=[dsj(WO)],
                 order_by=OB("units", "desc"), limit=3, covers="Largest June write-off by units and its reason.")
P["Q081"] = plan(SA, [S("audit_ts", C(SA, "audit_ts")), S("sku", C(SA, "sku")), S("book_prev_close", C(IB, "book_on_hand_close"))],
                 joins=[J(IB, [[C(SA, "sku"), C(IB, "sku")]])],
                 where=[EQ(C(SA, "status"), "empty"), EQ(DB(C(IB, "date"), F("day", C(SA, "audit_ts"))), 1), GT(C(IB, "book_on_hand_close"), 0)],
                 order_by=OB("audit_ts"), limit=200, layer=O,
                 covers="No hourly book exists; empty shelf audits where the previous day's closing book stock (the belief at 11:00) was above zero (Rules 1 and 2).")
P["Q082"] = plan(IB, [S("date", C(IB, "date")), S("sku", C(IB, "sku")), S("book_on_hand_close", C(IB, "book_on_hand_close"))],
                 where=[LT(C(IB, "book_on_hand_close"), 0)], order_by=OB("date"), limit=200, covers="Days and items whose closing book stock was below zero (1 to 28 June).")
P["Q083"] = plan(SC, [S("count_ts", C(SC, "count_ts")), S("sku", C(SC, "sku")), S("book_before", C(SC, "book_before")), S("counted", C(SC, "counted")), S("adjustment", C(SC, "adjustment"))],
                 where=[GT(F("abs", C(SC, "book_before")), 0), GT(OP("/", F("abs", OP("-", C(SC, "counted"), C(SC, "book_before"))), F("abs", C(SC, "book_before"))), 0.02)],
                 order_by=OB("count_ts"), limit=200, layer=O, covers="Stock counts where |counted - book| / |book| exceeds 2%.")
P["Q084"] = multi(
    plan(PL, [S("day", F("day", C(PL, "bill_ts"))), S("last_sale", A("max", C(PL, "bill_ts")))], where=[EQ(C(PL, "sku_scanned"), TM)],
         group_by=[F("day", C(PL, "bill_ts"))], order_by=OB("day"), limit=200, covers="Last till sale time of toned milk each day, 4 May to 28 June."),
    plan(WO, [S("units", A("sum", C(WO, "units")))], where=[EQ(C(WO, "sku"), TM)], covers="Toned milk pouches written off (June)."))
P["Q085"] = multi(
    book([A5], "2026-06-10", "2026-06-11", cov="Shelf on 11 June is not observed (no audit on a Thursday); closing book stock 10 and 11 June is a belief."),
    plan(PL, [S("hour", F("hour", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))],
         where=[EQ(C(PL, "sku_scanned"), A5), tsj(PL, "bill_ts", "2026-06-11", "2026-06-11")], group_by=[F("hour", C(PL, "bill_ts"))], order_by=OB("hour"), limit=30, layer=K,
         covers="Till sales of 5 kg atta by hour on 11 June."),
    audits([A5], "2026-06-08", "2026-06-12", cov="Nearest shelf audits (Tuesday 9 and Friday 12 June)."))
P["Q086"] = multi(
    plan(SA, [S("status", C(SA, "status")), S("audits", A("count"))], where=[EQ(C(SA, "sku"), A5), tsj(SA, "audit_ts")], group_by=[C(SA, "status")],
         covers="On-shelf availability of 5 kg atta from June shelf audits: share of audits 'on shelf'."),
    plan(IB, [S("days_book_positive", A("count"))], where=[EQ(C(IB, "sku"), A5), dsj(IB), GT(C(IB, "book_on_hand_close"), 0)],
         covers="Book-stock view: June days with closing book above zero (a belief, not the shelf)."),
    plan(IB, [S("days_recorded", A("count"))], where=[EQ(C(IB, "sku"), A5), dsj(IB)], covers="Book-stock view: all June days recorded, the base for the book share; books-and-tills view needs joins beyond this layer."))
P["Q087"] = multi(
    plan(DCA, [S("net_value_inr", A("sum", C(DCA, "value_at_cost_inr"))), S("gross_value_inr", A("sum", F("abs", C(DCA, "value_at_cost_inr"))))],
         where=[IN(C(DCA, "sku"), ATTA)], covers="Warehouse atta corrections 23 to 25 June: net and gross value at cost."),
    plan(SC, [S("sku", C(SC, "sku")), S("net_packs", A("sum", C(SC, "adjustment"))), S("gross_packs", A("sum", F("abs", C(SC, "adjustment"))))],
         where=[IN(C(SC, "sku"), ATTA)], group_by=[C(SC, "sku")],
         covers="Store atta count corrections, net and gross in packs; store value at cost needs the product cost from another table, beyond this layer."))
P["Q088"] = multi(
    plan(DCA, [S("adjusted_ts", C(DCA, "adjusted_ts")), S("sku", C(DCA, "sku")), S("slot", C(DCA, "slot")), S("cases", C(DCA, "cases")), S("units", C(DCA, "units")), S("reason", C(DCA, "reason"))],
         order_by=OB("adjusted_ts"), limit=200, covers="Warehouse corrections (23 to 25 June) with sign and cases, one side of possible mirror pairs."),
    plan(SC, [S("count_ts", C(SC, "count_ts")), S("sku", C(SC, "sku")), S("adjustment", C(SC, "adjustment")), S("trigger", C(SC, "trigger"))],
         where=[NE(C(SC, "adjustment"), 0)], order_by=OB("count_ts"), limit=200,
         covers="Store count corrections (packs) with sign, the other side; pairing across the two tables is not done in one table."))
P["Q089"] = plan(GR, [S("grn_id", C(GR, "grn_id")), S("line", C(GR, "line")), S("sku", C(GR, "sku_booked")), S("received_ts", C(GR, "received_ts")), S("units_booked", C(GR, "units_booked")),
                      S("count_ts", C(SC, "count_ts")), S("adjustment", C(SC, "adjustment")), S("trigger", C(SC, "trigger"))],
                 joins=[J(SC, [[C(GR, "sku_booked"), C(SC, "sku")]])],
                 where=[LT(C(GR, "received_ts"), C(SC, "count_ts")), LE(DB(C(GR, "received_ts"), C(SC, "count_ts")), 7), LT(C(SC, "adjustment"), 0)],
                 order_by=OB("received_ts"), limit=200, layer=O,
                 covers="Goods receipts followed within 7 days by a stock count of the same sku that cut the book (negative adjustment); the earliest count_ts per receipt is the next count.")
P["Q090"] = multi(
    audits([A5], "2026-06-19", "2026-06-26", cov="Cause not recorded; shelf audits of 5 kg atta 19 to 26 June."),
    book([A5], "2026-06-19", "2026-06-26", cov="Closing book stock of 5 kg atta 19 to 26 June (a belief)."),
    plan(GR, [S("received_ts", C(GR, "received_ts")), S("shipment_id", C(GR, "shipment_id")), S("line", C(GR, "line")), S("asn_sku", C(GR, "asn_sku")), S("sku_booked", C(GR, "sku_booked")),
              S("asn_units", C(GR, "asn_units")), S("units_booked", C(GR, "units_booked"))],
         where=[OR(IN(C(GR, "sku_booked"), ATTA), IN(C(GR, "asn_sku"), ATTA)), tsj(GR, "received_ts", "2026-06-15", "2026-06-26")], order_by=OB("received_ts"), limit=200, layer=K,
         covers="Atta receipts 15 to 26 June, notice sku versus booked sku."),
    plan(DCA, [S("adjusted_ts", C(DCA, "adjusted_ts")), S("sku", C(DCA, "sku")), S("slot", C(DCA, "slot")), S("cases", C(DCA, "cases")), S("reason", C(DCA, "reason"))],
         where=[IN(C(DCA, "sku"), ATTA), tsj(DCA, "adjusted_ts", "2026-06-20", "2026-06-26")], order_by=OB("adjusted_ts"), limit=200, layer=K, covers="Warehouse atta corrections 23 to 25 June with recorded reasons."))
P["Q091"] = multi(
    plan(SC, [S("count_ts", C(SC, "count_ts")), S("sku", C(SC, "sku")), S("book_before", C(SC, "book_before")), S("counted", C(SC, "counted")), S("adjustment", C(SC, "adjustment")), S("trigger", C(SC, "trigger"))],
         where=[IN(C(SC, "sku"), ATTA)], order_by=OB("count_ts"), limit=200, layer=K,
         covers="Theft is not recorded (cause); store count corrections of atta."),
    plan(DCA, [S("adjusted_ts", C(DCA, "adjusted_ts")), S("sku", C(DCA, "sku")), S("slot", C(DCA, "slot")), S("cases", C(DCA, "cases")), S("units", C(DCA, "units")), S("reason", C(DCA, "reason"))],
         where=[IN(C(DCA, "sku"), ATTA), tsj(DCA, "adjusted_ts", "2026-06-20", "2026-06-26")], order_by=OB("adjusted_ts"), limit=200, layer=K,
         covers="Warehouse atta corrections - mirror-image corrections on lookalike items point to a mis-pick, not theft (Rule 5)."),
    plan(GR, [S("received_ts", C(GR, "received_ts")), S("shipment_id", C(GR, "shipment_id")), S("line", C(GR, "line")), S("asn_sku", C(GR, "asn_sku")), S("sku_booked", C(GR, "sku_booked")), S("units_booked", C(GR, "units_booked"))],
         where=[OR(IN(C(GR, "sku_booked"), ATTA), IN(C(GR, "asn_sku"), ATTA))], order_by=OB("received_ts"), limit=200, layer=K,
         covers="Atta receipts in June: booked from the notice, not the pack code."))
P["Q092"] = multi(
    plan(PL, [S("hour", F("hour", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))], where=[EQ(C(PL, "sku_scanned"), A5), tsj(PL, "bill_ts", "2026-06-23", "2026-06-23")],
         group_by=[F("hour", C(PL, "bill_ts"))], order_by=OB("hour"), limit=30, layer=K,
         covers="Cause not recorded; 5 kg atta till sales by hour on Tuesday 23 June."),
    plan(GR, [S("received_ts", C(GR, "received_ts")), S("shipment_id", C(GR, "shipment_id")), S("line", C(GR, "line")), S("sscc", C(GR, "sscc")), S("asn_sku", C(GR, "asn_sku")),
              S("sku_booked", C(GR, "sku_booked")), S("asn_units", C(GR, "asn_units")), S("units_booked", C(GR, "units_booked"))],
         where=[OR(IN(C(GR, "sku_booked"), ATTA), IN(C(GR, "asn_sku"), ATTA)), tsj(GR, "received_ts", "2026-06-18", "2026-06-23")], order_by=OB("received_ts"), limit=200, layer=K,
         covers="Atta receipt lines 18 to 23 June (shipment, line, notice versus booked) - booked by pallet label against the notice."),
    plan(PK, [S("pick_ts", C(PK, "pick_ts")), S("shipment_id", C(PK, "shipment_id")), S("line", C(PK, "line")), S("sku", C(PK, "sku")), S("slot", C(PK, "slot")),
              S("cases_ordered", C(PK, "cases_ordered")), S("cases_confirmed", C(PK, "cases_confirmed")), S("confirmed_by", C(PK, "confirmed_by"))],
         where=[IN(C(PK, "sku"), ATTA), tsj(PK, "pick_ts", "2026-06-17", "2026-06-23")], order_by=OB("pick_ts"), limit=200, layer=K,
         covers="Atta picks 17 to 23 June confirmed by slot scan, not by the pack code (Rule 7)."),
    plan(DCA, [S("adjusted_ts", C(DCA, "adjusted_ts")), S("sku", C(DCA, "sku")), S("slot", C(DCA, "slot")), S("cases", C(DCA, "cases")), S("reason", C(DCA, "reason"))],
         where=[IN(C(DCA, "sku"), ATTA), tsj(DCA, "adjusted_ts", "2026-06-20", "2026-06-26")], order_by=OB("adjusted_ts"), limit=200, layer=K,
         covers="Warehouse atta corrections 23 to 25 June showing what was really picked."))
P["Q093"] = multi(
    plan(FC, [S("forecast_units", A("sum", C(FC, "forecast_units_per_day")))], where=[EQ(C(FC, "sku"), A5), dsj(FC)], layer=K,
         covers="Checks the 13% premise: June forecast total for 5 kg atta; shopper demand is not recorded (forecast_vs_demand)."),
    sum_units(A5, layer=K, cov="June recorded sales of 5 kg atta - the forecast can be scored only against sales, which understate demand when the shelf was empty."),
    audits([A5], status="empty", cov="Empty-shelf audits in June: sales below forecast may be lost sales, not over-forecast."))
P["Q094"] = multi(
    plan(FC, [S("book_on_hand", C(FC, "book_on_hand")), S("forecast_units_per_day", C(FC, "forecast_units_per_day")),
              S("days_of_supply", OP("/", C(FC, "book_on_hand"), C(FC, "forecast_units_per_day")))],
         where=[EQ(C(FC, "sku"), A5), EQ(C(FC, "date"), "2026-06-11")], layer=K,
         covers="Checks the 2.3 days-of-supply premise on 11 June from book stock (a belief) over forecast."),
    plan(PL, [S("hour", F("hour", C(PL, "bill_ts"))), S("units", A("sum", C(PL, "qty")))], where=[EQ(C(PL, "sku_scanned"), A5), tsj(PL, "bill_ts", "2026-06-11", "2026-06-11")],
         group_by=[F("hour", C(PL, "bill_ts"))], order_by=OB("hour"), limit=30, layer=K, covers="Checks the no-sales premise: 5 kg atta till sales by hour on 11 June."),
    audits([A5], "2026-06-08", "2026-06-12", cov="Cause not recorded; nearest shelf audits around 11 June (Rule 2: silence with stock on the books means look at the shelf)."))
P["Q095"] = multi(
    plan(SC, [S("count_ts", C(SC, "count_ts")), S("book_before", C(SC, "book_before")), S("counted", C(SC, "counted")), S("adjustment", C(SC, "adjustment")), S("trigger", C(SC, "trigger"))],
         where=[EQ(C(SC, "sku"), TM)], order_by=OB("count_ts"), limit=200, layer=K,
         covers="No table identifies cashiers or shoplifters (person_identity; cause); checks the 55-pouch premise against toned milk counts."),
    plan(WO, [S("reason", C(WO, "reason")), S("units", A("sum", C(WO, "units")))], where=[EQ(C(WO, "sku"), TM), dsj(WO)], group_by=[C(WO, "reason")], layer=K,
         covers="Toned milk write-offs in June, an alternative recorded explanation for missing pouches."))
P["Q096"] = multi(
    plan(DS, [S("sku", C(DS, "sku")), S("cost_inr", C(PR, "cost_inr")), S("price_inr", C(PR, "price_inr")), S("units", A("sum", C(DS, "units_sold"))), S("revenue_inr", A("sum", C(DS, "revenue_inr")))],
         joins=[J(PR, [[C(DS, "sku"), C(PR, "sku")]])], where=[EQ(C(DS, "sku"), TM), dsj()], group_by=[C(DS, "sku"), C(PR, "cost_inr"), C(PR, "price_inr")], layer=K,
         covers="Checks the margin premise: June toned milk units and revenue with the single cost per pouch; list margin = revenue minus units times cost (list_margin, not a real margin)."),
    plan(WO, [S("sku", C(WO, "sku")), S("cost_inr", C(PR, "cost_inr")), S("units", A("sum", C(WO, "units")))],
         joins=[J(PR, [[C(WO, "sku"), C(PR, "sku")]])], where=[EQ(C(WO, "sku"), TM), dsj(WO)], group_by=[C(WO, "sku"), C(PR, "cost_inr")], layer=K,
         covers="June toned milk waste units with the single cost; waste at cost = units times cost, to check margin after waste."),
    audits([TM], status="empty", cov="Shoppers leaving without milk are not recorded in till records (absent_event); empty toned milk audits in June are the only evidence; the effect of a 5% cut cannot be read from records."))
P["Q097"] = multi(
    plan(SH, [S("shipment_id", C(SH, "shipment_id")), S("arrived_ts", C(SH, "arrived_ts")), S("slot_start", C(SH, "slot_start")), S("slot_end", C(SH, "slot_end"))],
         where=[tsj(SH, "arrived_ts", "2026-06-22", "2026-06-22")], order_by=OB("arrived_ts"), limit=50, layer=K,
         covers="Checks the premise: shipments arriving 22 June against their slot."),
    plan(GR, [S("shipment_id", C(GR, "shipment_id")), S("line", C(GR, "line")), S("sscc", C(GR, "sscc")), S("asn_sku", C(GR, "asn_sku")), S("sku_booked", C(GR, "sku_booked")),
              S("asn_units", C(GR, "asn_units")), S("units_booked", C(GR, "units_booked")), S("receipt_method", C(GR, "receipt_method"))],
         where=[tsj(GR, "received_ts", "2026-06-22", "2026-06-22")], order_by=OB("line"), limit=200, layer=K,
         covers="22 June receipt lines: zero discrepancy means the notice was copied (pallet label scan against the notice), not that packs were checked (Rule 12)."),
    plan(PK, [S("pick_ts", C(PK, "pick_ts")), S("shipment_id", C(PK, "shipment_id")), S("line", C(PK, "line")), S("sku", C(PK, "sku")), S("slot", C(PK, "slot")), S("cases_confirmed", C(PK, "cases_confirmed"))],
         where=[IN(C(PK, "sku"), ATTA), tsj(PK, "pick_ts", "2026-06-17", "2026-06-22")], order_by=OB("pick_ts"), limit=200, layer=K,
         covers="Atta picks before 22 June confirmed by slot label, not the pack code."),
    plan(DCA, [S("adjusted_ts", C(DCA, "adjusted_ts")), S("sku", C(DCA, "sku")), S("slot", C(DCA, "slot")), S("cases", C(DCA, "cases")), S("units", C(DCA, "units")), S("reason", C(DCA, "reason"))],
         where=[IN(C(DCA, "sku"), ATTA), tsj(DCA, "adjusted_ts", "2026-06-20", "2026-06-26")], order_by=OB("adjusted_ts"), limit=200, layer=K,
         covers="No table identifies who stole (person_identity); warehouse atta corrections that may explain the missing bags as a mis-pick."))
P["Q098"] = multi(
    plan(DCA, [S("net_value_inr", A("sum", C(DCA, "value_at_cost_inr"))), S("gross_value_inr", A("sum", F("abs", C(DCA, "value_at_cost_inr"))))],
         where=[IN(C(DCA, "sku"), ATTA)], layer=K,
         covers="Checks the ₹80 premise: warehouse atta corrections, net versus gross at cost (Rule 5: mirror-image corrections are one event)."),
    plan(SC, [S("sku", C(SC, "sku")), S("cost_inr", C(PR, "cost_inr")), S("net_packs", A("sum", C(SC, "adjustment"))), S("gross_packs", A("sum", F("abs", C(SC, "adjustment"))))],
         joins=[J(PR, [[C(SC, "sku"), C(PR, "sku")]])], where=[IN(C(SC, "sku"), ATTA), tsj(SC, "count_ts")], group_by=[C(SC, "sku"), C(PR, "cost_inr")], layer=K,
         covers="Store atta count corrections in June, net versus gross packs with the single cost per pack (value = packs times cost); why to investigate is a judgment, the gross is the evidence."))
P["Q099"] = multi(
    plan(FC, [S("date", C(FC, "date")), S("sku", C(FC, "sku")), S("ordered_units", C(FC, "ordered_units"))], where=[GT(C(FC, "ordered_units"), 0), dsj(FC)],
         order_by=OB("date"), limit=200, layer=O, covers="June forecast rows that triggered an order (ordered_units > 0)."),
    plan(FC, [S("rows_equal", A("count"))], where=[EQ(OP("+", C(FC, "book_on_hand"), C(FC, "on_order")), C(FC, "reorder_point")), dsj(FC)], layer=O,
         covers="June forecast rows where book_on_hand + on_order equals reorder_point."),
    plan(FC, [S("rows_below", A("count"))], where=[LT(OP("+", C(FC, "book_on_hand"), C(FC, "on_order")), C(FC, "reorder_point")), dsj(FC)], layer=O,
         covers="June forecast rows where book_on_hand + on_order falls below reorder_point."))
P["Q100"] = plan(WO, [S("date", C(WO, "date")), S("lines", A("count"))], where=[dsj(WO)], group_by=[C(WO, "date")], order_by=OB("date"), limit=40,
                 covers="June dates with write-offs; gaps between consecutive dates (and to 1 and 28 June) are the zero-write-off streaks.")
P["Q101"] = multi(
    plan(FD, [S("sku", C(FD, "sku")), S("delivered_units", A("sum", C(FD, "units")))], where=[tsj(FD, "delivery_ts")], group_by=[C(FD, "sku")],
         covers="June delivered units per fresh SKU (numerator base for the percentage)."),
    plan(WO, [S("sku", C(WO, "sku")), S("expired_units", A("sum", C(WO, "units")))], where=[EQ(C(WO, "reason"), "expired"), dsj(WO)], group_by=[C(WO, "sku")],
         covers="June units written off as expired per SKU; percentage = expired over delivered for each fresh SKU."))

json.dump(P, open("/tmp/moe/s2/plans-opus-b1.json", "w"), indent=1, ensure_ascii=False)
print(len(P), sum(1 for v in P.values() if "cannot" in v))
