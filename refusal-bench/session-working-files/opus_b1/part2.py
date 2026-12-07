import json, sys
sys.path.insert(0, "/home/claude/opus_b1")
from lib import *

P = {}

def audits(sku, lo, hi, layer, covers, only_empty=False):
    w = [eq(c(AUD, "sku"), sku), btw(day(c(AUD, "audit_ts")), lo, hi)]
    if only_empty: w.append(eq(c(AUD, "status"), "empty"))
    return plan(AUD, [S("audit_ts", c(AUD, "audit_ts")), S("status", c(AUD, "status"))], layer, covers,
                where=w, order_by=[OB("audit_ts")])

def daily(sku, lo, hi, layer, covers):
    return plan(DS, [S("date", c(DS, "date")), S("units_sold", c(DS, "units_sold")), S("revenue_inr", c(DS, "revenue_inr"))],
                layer, covers, where=[eq(c(DS, "sku"), sku), btw(c(DS, "date"), lo, hi)], order_by=[OB("date")])

def book(sku, lo, hi, layer, covers):
    return plan(BOOK, [S("date", c(BOOK, "date")), S("book_on_hand_close", c(BOOK, "book_on_hand_close"))], layer, covers,
                where=[eq(c(BOOK, "sku"), sku), btw(c(BOOK, "date"), lo, hi)], order_by=[OB("date")])

def hourly_sales(sku, d, layer, covers):
    return plan(POS, [S("hour", hour(c(POS, "bill_ts"))), S("units", agg("sum", c(POS, "qty"))), S("last_sale", agg("max", c(POS, "bill_ts")))], layer, covers,
                where=[eq(c(POS, "sku_scanned"), sku), eq(day(c(POS, "bill_ts")), d)], group_by=[hour(c(POS, "bill_ts"))], order_by=[OB("hour")])

def sc_list(skus, layer, covers, lo=None, hi=None):
    w = [isin(c(SC, "sku"), skus)]
    if lo: w.append(btw(day(c(SC, "count_ts")), lo, hi))
    return plan(SC, [S("sku", c(SC, "sku")), S("count_ts", c(SC, "count_ts")), S("trigger", c(SC, "trigger")), S("book_before", c(SC, "book_before")),
                     S("counted", c(SC, "counted")), S("adjustment", c(SC, "adjustment"))], layer, covers, where=w, order_by=[OB("count_ts")])

P["Q049"] = plan(POS, [S("hour", hour(c(POS, "bill_ts"))),
                       S("avg_basket_inr", op("/", agg("sum", c(POS, "line_amount")), agg("count_distinct", c(POS, "bill_id")))),
                       S("bills", agg("count_distinct", c(POS, "bill_id")))], "schema",
    "Average rupees per bill on June till lines by hour of bill_ts (07:00-21:00); till lines hold only the eleven followed items, so this is their basket value, not the full bill.",
    where=[btw(day(c(POS, "bill_ts")), *JUNE), btw(hour(c(POS, "bill_ts")), 7, 21)], group_by=[hour(c(POS, "bill_ts"))],
    order_by=[OB("avg_basket_inr", "desc")])

WEEKEND = ["2026-05-09", "2026-05-10", "2026-05-16", "2026-05-17", "2026-05-23", "2026-05-24", "2026-05-30", "2026-05-31"]
WEEKDAY = [f"2026-05-{d:02d}" for d in list(range(4, 9)) + list(range(11, 16)) + list(range(18, 23)) + list(range(25, 30))]
def wpart(days, label):
    return plan(POS, [S("units", agg("sum", c(POS, "qty"))), S("days_with_sales", agg("count_distinct", day(c(POS, "bill_ts")))),
                      S("units_per_day", op("/", agg("sum", c(POS, "qty")), agg("count_distinct", day(c(POS, "bill_ts")))))], "schema",
        f"Sona masoori rice 5 kg units on May till lines on {label} (till lines start 4 May; daily sales table has no May rows), per day with sales.",
        where=[eq(c(POS, "sku_scanned"), "RICE-SM-5KG"), isin(day(c(POS, "bill_ts")), days)])
P["Q050"] = multi(wpart(WEEKDAY, "weekdays (Mon-Fri)"), wpart(WEEKEND, "weekend days (Sat-Sun)"))

P["Q051"] = multi(
    plan(POS, [S("distinct_gtins", agg("count_distinct", c(POS, "gtin_scanned")))], "schema", "Distinct gtin_scanned values on till lines."),
    plan(POS, [S("gtin_scanned", c(POS, "gtin_scanned")), S("product_sku", c(PR, "sku")), S("lines", agg("count"))], "ontology",
         "Each scanned GTIN matched to products.gtin by left join; a blank product_sku means no match.",
         joins=[J(PR, [[c(POS, "gtin_scanned"), c(PR, "gtin")]], "left")], group_by=[c(POS, "gtin_scanned"), c(PR, "sku")], order_by=[OB("gtin_scanned")]))

P["Q052"] = multi(
    plan(POS, [S("bill_id", c(POS, "bill_id")), S("lines", agg("count")), S("followed_items_inr", agg("sum", c(POS, "line_amount")))], "schema",
         "June bills with the most till lines (eleven followed items only).",
         where=[btw(day(c(POS, "bill_ts")), *JUNE)], group_by=[c(POS, "bill_id")], order_by=[OB("lines", "desc")], limit=5),
    plan(PAY, [S("bill_id", c(PAY, "bill_id")), S("amount_inr", c(PAY, "amount_inr")), S("ts", c(PAY, "ts"))], "schema",
         "June bill with the highest total, from approved payments (Bills and takings definition: bill totals come from payments).",
         where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)], order_by=[OB("amount_inr", "desc")], limit=5),
    plan(POS, [S("bill_id", c(POS, "bill_id")), S("followed_items_inr", agg("sum", c(POS, "line_amount")))], "schema",
         "June bills with the highest till-line total (eleven followed items only), for comparison with the payment total.",
         where=[btw(day(c(POS, "bill_ts")), *JUNE)], group_by=[c(POS, "bill_id")], order_by=[OB("followed_items_inr", "desc")], limit=5))

def dsrange(lo, hi):
    return plan(DS, [S("sku", c(DS, "sku")), S("date", c(DS, "date")), S("units_sold", c(DS, "units_sold"))], "schema",
        f"Daily units_sold per product {lo} to {hi}; consecutive-day percentage drops are read from these rows.",
        where=[btw(c(DS, "date"), lo, hi)], order_by=[OB("sku"), OB("date")], limit=200)
P["Q053"] = multi(dsrange("2026-06-01", "2026-06-15"), dsrange("2026-06-15", "2026-06-30"))

P["Q054"] = multi(
    plan(DS, [S("units", agg("sum", c(DS, "units_sold"))), S("revenue_inr", agg("sum", c(DS, "revenue_inr"))), S("days", agg("count_distinct", c(DS, "date")))], "schema",
         "June totals from daily sales (eleven followed items, 1-28 June).", where=[btw(c(DS, "date"), *JUNE)]),
    plan(POS, [S("units", agg("sum", c(POS, "qty"))), S("revenue_inr", agg("sum", c(POS, "line_amount"))), S("days", agg("count_distinct", day(c(POS, "bill_ts"))))], "schema",
         "Daily sales hold no May rows, so May totals come from till lines (eleven followed items, 4-31 May).", where=[btw(day(c(POS, "bill_ts")), *MAY)]))

P["Q055"] = plan(DS, [S("units", agg("sum", c(DS, "units_sold"))), S("days_recorded", agg("count_distinct", c(DS, "date"))), S("last_day", agg("max", c(DS, "date")))], "schema",
    "5 kg atta units over June; checks the premise of 30 days: daily sales cover only 1-28 June.", where=ds_june(A5))

P["Q056"] = plan(POS, [S("sku", c(PR, "sku")), S("name", c(PR, "name")), S("revenue_inr", agg("sum", c(POS, "line_amount")))], "ontology",
    "Revenue by product on till lines, joined on the pack code (sku_scanned = products.sku), not on name: Rule 7 forbids matching on product name and till lines have no name column.",
    joins=[J(PR, [[c(POS, "sku_scanned"), c(PR, "sku")]])], group_by=[c(PR, "sku"), c(PR, "name")], order_by=[OB("revenue_inr", "desc")])

P["Q057"] = plan(POS, [S("lines", agg("count")), S("units", agg("sum", c(POS, "qty")))], "knowledge",
    "Product returns are not recorded (UPI refunds answer extra debits, not returned goods); this checks June till lines of toor dal with negative quantity, the only possible trace of a return.",
    where=[eq(c(POS, "sku_scanned"), "DAL-TOOR-1KG"), cmp("<", c(POS, "qty"), 0), btw(day(c(POS, "bill_ts")), *JUNE)])

P["Q058"] = plan(PAY, [S("takings_inr", agg("sum", c(PAY, "amount_inr"))), S("bills", agg("count_distinct", c(PAY, "bill_id")))], "schema",
    "June takings = sum of approved payments (Bills and takings definition).",
    where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)])

P["Q059"] = plan(AUD, [S("status", c(AUD, "status")), S("audits", agg("count")), S("first", agg("min", c(AUD, "audit_ts"))), S("last", agg("max", c(AUD, "audit_ts")))], "knowledge",
    "Hours off the shelf are not recorded (shelf_hours); June 11:00 audits of 5 kg atta by status are the only shelf observations.",
    where=[eq(c(AUD, "sku"), A5), btw(day(c(AUD, "audit_ts")), *JUNE)], group_by=[c(AUD, "status")])

P["Q060"] = multi(
    plan(SC, [S("trigger", c(SC, "trigger")), S("counts", agg("count")), S("net_adjustment_packs", agg("sum", c(SC, "adjustment"))), S("gross_adjustment_packs", agg("sum", fabs(c(SC, "adjustment"))))], "knowledge",
         "June store count corrections by trigger; no record says whether a shortfall was theft or a counting error (cause).",
         where=[btw(day(c(SC, "count_ts")), *JUNE)], group_by=[c(SC, "trigger")]),
    plan(DCA, [S("reason", c(DCA, "reason")), S("units", agg("sum", c(DCA, "units"))), S("value_at_cost_inr", agg("sum", c(DCA, "value_at_cost_inr")))], "knowledge",
         "Warehouse stock adjustments by recorded reason (count variances, no theft reason recorded); mirror-image corrections may be one event (Rule 5).",
         where=[btw(day(c(DCA, "adjusted_ts")), *JUNE)], group_by=[c(DCA, "reason")]))

P["Q061"] = multi(
    plan(GR, [S("received_ts", c(GR, "received_ts")), S("shipment_id", c(GR, "shipment_id")), S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")), S("units_booked", c(GR, "units_booked"))], "knowledge",
         "Shelf restock times are not recorded (restock_times); June back-door receipts of 5 kg atta are the nearest record.",
         where=[OR(eq(c(GR, "sku_booked"), A5), eq(c(GR, "asn_sku"), A5)), btw(day(c(GR, "received_ts")), *JUNE)], order_by=[OB("received_ts")]),
    audits(A5, *JUNE, "knowledge", "June shelf audits of 5 kg atta: the only shelf observations, twice a week at 11:00, so no restock duration can be measured."))

P["Q062"] = multi(
    plan(FC_T, [S("forecast_units", agg("sum", c(FC_T, "forecast_units_per_day"))), S("days", agg("count_distinct", c(FC_T, "date")))], "knowledge",
         "June forecast units of 5 kg atta; demand is not recorded (forecast_vs_demand), so it can only be scored against recorded sales.",
         where=[eq(c(FC_T, "sku"), A5), btw(c(FC_T, "date"), *JUNE)]),
    plan(DS, [S("units_sold", agg("sum", c(DS, "units_sold"))), S("days", agg("count_distinct", c(DS, "date")))], "knowledge",
         "June recorded sales of 5 kg atta, the only available score for the forecast (sales understate demand on empty-shelf days).", where=ds_june(A5)),
    audits(A5, *JUNE, "knowledge", "June shelf audits of 5 kg atta mark days when sales understate demand."))

P["Q063"] = plan(WO, [S("lines", agg("count"))], "schema", "June write-off rows with reason 'expired'.",
    where=[eq(c(WO, "reason"), "expired"), btw(c(WO, "date"), *JUNE)])
P["Q064"] = plan(WO, [S("units", agg("sum", c(WO, "units")))], "schema", "Units written off as expired in June.",
    where=[eq(c(WO, "reason"), "expired"), btw(c(WO, "date"), *JUNE)])
P["Q065"] = plan(AUD, [S("rows", agg("count"))], "schema", "June shelf-audit rows with status 'empty'.",
    where=[eq(c(AUD, "status"), "empty"), btw(day(c(AUD, "audit_ts")), *JUNE)])

P["Q066"] = plan(WO, [S("date", c(WO, "date")), S("sku", c(WO, "sku")), S("units", c(WO, "units"))], "knowledge",
    "June write-offs with reason 'damaged'; the cause of damage (handling, fridge, late delivery) is not recorded (cause).",
    where=[eq(c(WO, "reason"), "damaged"), btw(c(WO, "date"), *JUNE)], order_by=[OB("date")])

P["Q067"] = plan(FC_T, [S("method", c(FC_T, "method")), S("rows", agg("count"))], "knowledge",
    "The records show which forecast method was used, not why it was chosen (cause).", group_by=[c(FC_T, "method")])

P["Q068"] = cannot("Fridge temperatures are not recorded in any table.")

P["Q069"] = multi(
    book(A5, "2026-06-09", "2026-06-10", "knowledge", "Shelf quantity at 3 pm is not recorded; closing book stock of 5 kg atta on 9 and 10 June is a belief (Rule 1), not the shelf."),
    plan(POS, [S("units", agg("sum", c(POS, "qty"))), S("last_sale", agg("max", c(POS, "bill_ts")))], "knowledge",
         "5 kg atta sold on 10 June before 15:00 on till lines; with the 9 June close this gives book stock at 3 pm, still not a shelf count.",
         where=[eq(c(POS, "sku_scanned"), A5), eq(day(c(POS, "bill_ts")), "2026-06-10"), cmp("<", c(POS, "bill_ts"), "2026-06-10T15:00")]),
    audits(A5, "2026-06-09", "2026-06-12", "knowledge", "Nearest shelf observations: 11:00 audits on Tue 9 and Fri 12 June (no audit on Wed 10 June)."))

P["Q070"] = plan(SC, [S("counts", agg("count"))], "schema", "June stock counts with trigger 'manager request after complaints'.",
    where=[eq(c(SC, "trigger"), "manager request after complaints"), btw(day(c(SC, "count_ts")), *JUNE)])
P["Q071"] = plan(WO, [S("days", agg("count_distinct", c(WO, "date")))], "schema", "Distinct June dates with at least one write-off.",
    where=[btw(c(WO, "date"), *JUNE)])
P["Q072"] = cannot("No stock counts are recorded for January-March 2026; stock counts cover June 2026 only.")

CURD = "CURD-500G"
P["Q073"] = multi(
    plan(WO, [S("date", c(WO, "date")), S("units", c(WO, "units"))], "knowledge",
         "Days and units of curd written off as expired in June; the cause (over-ordering, slow sales, warm fridge) is not recorded and fridge temperature is not in any table.",
         where=[eq(c(WO, "sku"), CURD), eq(c(WO, "reason"), "expired"), btw(c(WO, "date"), *JUNE)], order_by=[OB("date")]),
    plan(FD, [S("delivery_ts", c(FD, "delivery_ts")), S("units", c(FD, "units")), S("use_by", c(FD, "use_by")), S("route", c(FD, "route"))], "knowledge",
         "June fresh deliveries of curd with use-by dates, evidence on how much was ordered against shelf life (Rule 6).",
         where=[eq(c(FD, "sku"), CURD), btw(day(c(FD, "delivery_ts")), *JUNE)], order_by=[OB("delivery_ts")]),
    daily(CURD, *JUNE, "knowledge", "June daily curd sales, evidence on whether sales were slow before the expiry days."),
    plan(FC_T, [S("date", c(FC_T, "date")), S("forecast_units_per_day", c(FC_T, "forecast_units_per_day")), S("ordered_units", c(FC_T, "ordered_units"))], "knowledge",
         "June curd forecast and ordered units, evidence on over-ordering against the 28-day mean.",
         where=[eq(c(FC_T, "sku"), CURD), btw(c(FC_T, "date"), *JUNE)], order_by=[OB("date")]))

P["Q074"] = multi(
    plan(WO, [S("reason", c(WO, "reason")), S("units", agg("sum", c(WO, "units")))], "schema", "June write-off units by reason (damaged, expired).",
         where=[btw(c(WO, "date"), *JUNE)], group_by=[c(WO, "reason")]),
    plan(SC, [S("net_adjustment_packs", agg("sum", c(SC, "adjustment"))), S("shortfall_counts", agg("count"))], "knowledge",
         "June stock-count shortfalls (negative adjustments, packs); theft and counting error are not told apart in any record (cause).",
         where=[cmp("<", c(SC, "adjustment"), 0), btw(day(c(SC, "count_ts")), *JUNE)]))

P["Q075"] = plan(WO, [S("products", agg("count_distinct", c(WO, "sku")))], "schema", "Distinct products written off in June.",
    where=[btw(c(WO, "date"), *JUNE)])
P["Q076"] = plan(SC, [S("counts", agg("count"))], "schema", "June stock counts where counted differs from book_before.",
    where=[ne(c(SC, "counted"), c(SC, "book_before")), btw(day(c(SC, "count_ts")), *JUNE)])

P["Q077"] = plan(AUD, [S("sku", c(AUD, "sku")), S("audit_ts", c(AUD, "audit_ts"))], "knowledge",
    "Whether an empty audit missed a hidden product is not recorded; these are the June audit rows marked empty, to be set against same-day sales (Rule 2).",
    where=[eq(c(AUD, "status"), "empty"), btw(day(c(AUD, "audit_ts")), *JUNE)], order_by=[OB("audit_ts")])

P["Q078"] = plan(AUD, [S("days", agg("count_distinct", day(c(AUD, "audit_ts"))))], "schema", "Distinct June days the 5 kg atta audit row says 'empty'.",
    where=[eq(c(AUD, "sku"), A5), eq(c(AUD, "status"), "empty"), btw(day(c(AUD, "audit_ts")), *JUNE)])
P["Q079"] = plan(AUD, [S("products", agg("count_distinct", c(AUD, "sku")))], "schema", "Distinct products with an empty audit row in June.",
    where=[eq(c(AUD, "status"), "empty"), btw(day(c(AUD, "audit_ts")), *JUNE)])
P["Q080"] = plan(WO, [S("date", c(WO, "date")), S("sku", c(WO, "sku")), S("reason", c(WO, "reason")), S("units", c(WO, "units"))], "schema",
    "Largest June write-off by units, with its recorded reason.", where=[btw(c(WO, "date"), *JUNE)], order_by=[OB("units", "desc")], limit=3)

def empty_vs_book(lag, label):
    return plan(AUD, [S("sku", c(AUD, "sku")), S("audit_ts", c(AUD, "audit_ts")), S("book_date", c(BOOK, "date")), S("book_on_hand_close", c(BOOK, "book_on_hand_close"))], "ontology",
        f"There is no hourly book, only a daily close; empty audits matched to the {label} closing book stock above zero (Rule 1: book is a belief, the audit is the shelf).",
        joins=[J(BOOK, [[c(AUD, "sku"), c(BOOK, "sku")]])],
        where=[eq(c(AUD, "status"), "empty"), eq(db(c(BOOK, "date"), day(c(AUD, "audit_ts"))), lag), cmp(">", c(BOOK, "book_on_hand_close"), 0)],
        order_by=[OB("audit_ts")])
P["Q081"] = multi(empty_vs_book(1, "previous day's (the stock believed at the 11:00 audit)"), empty_vs_book(0, "same day's"))

P["Q082"] = plan(BOOK, [S("date", c(BOOK, "date")), S("sku", c(BOOK, "sku")), S("book_on_hand_close", c(BOOK, "book_on_hand_close"))], "schema",
    "Days and products with closing book stock below zero.", where=[cmp("<", c(BOOK, "book_on_hand_close"), 0)], order_by=[OB("date")])

P["Q083"] = plan(SC, [S("sku", c(SC, "sku")), S("count_ts", c(SC, "count_ts")), S("book_before", c(SC, "book_before")), S("counted", c(SC, "counted")),
                      S("adjustment", c(SC, "adjustment")), S("gap_share", op("/", fabs(op("-", c(SC, "counted"), c(SC, "book_before"))), c(SC, "book_before")))], "schema",
    "Stock counts where |counted - book_before| / book_before exceeds 2%.",
    where=[cmp(">", op("/", fabs(op("-", c(SC, "counted"), c(SC, "book_before"))), c(SC, "book_before")), 0.02)], order_by=[OB("count_ts")])

P["Q084"] = multi(
    plan(POS, [S("day", day(c(POS, "bill_ts"))), S("last_sale", agg("max", c(POS, "bill_ts")))], "schema", "Time of the last toned milk till line each day (4 May-28 June).",
         where=[eq(c(POS, "sku_scanned"), TM)], group_by=[day(c(POS, "bill_ts"))], order_by=[OB("day")]),
    plan(WO, [S("reason", c(WO, "reason")), S("units", agg("sum", c(WO, "units")))], "schema", "Toned milk pouches written off (June), by reason.",
         where=[eq(c(WO, "sku"), TM)], group_by=[c(WO, "reason")]))

P["Q085"] = multi(
    hourly_sales(A5, "2026-06-11", "ontology", "5 kg atta till sales by hour on Thu 11 June; silence while the books show stock means look at the shelf (Rule 2)."),
    book(A5, "2026-06-10", "2026-06-11", "ontology", "Closing book stock of 5 kg atta on 10 and 11 June: a belief, not the shelf (Rule 1)."),
    audits(A5, "2026-06-09", "2026-06-12", "ontology", "On-shelf availability: nearest 11:00 audits on Tue 9 and Fri 12 June (no audit on Thursday 11 June)."))

P["Q086"] = multi(
    plan(AUD, [S("status", c(AUD, "status")), S("audits", agg("count"))], "ontology",
         "On-shelf availability of 5 kg atta in June: share of 11:00 audits with status 'on shelf'.",
         where=[eq(c(AUD, "sku"), A5), btw(day(c(AUD, "audit_ts")), *JUNE)], group_by=[c(AUD, "status")]),
    book(A5, *JUNE, "ontology", "Book view: days in June with closing book stock above zero (a belief, Rule 1)."),
    daily(A5, *JUNE, "ontology", "Books-and-tills view: June days with zero sales while the book shows stock are suspect days (Rule 2)."))

P["Q087"] = multi(
    plan(DCA, [S("sku", c(DCA, "sku")), S("net_inr", agg("sum", c(DCA, "value_at_cost_inr"))), S("gross_inr", agg("sum", fabs(c(DCA, "value_at_cost_inr")))), S("net_cases", agg("sum", c(DCA, "cases")))], "schema",
         "Warehouse (DC) atta stock adjustments: net and gross value at cost, by product.",
         where=[isin(c(DCA, "sku"), ATTA)], group_by=[c(DCA, "sku")]),
    plan(SC, [S("sku", c(SC, "sku")), S("cost_inr", c(PR, "cost_inr")), S("net_inr", op("*", agg("sum", c(SC, "adjustment")), c(PR, "cost_inr"))), S("gross_inr", op("*", agg("sum", fabs(c(SC, "adjustment"))), c(PR, "cost_inr"))),
              S("net_packs", agg("sum", c(SC, "adjustment")))], "ontology",
         "Store count corrections of atta valued at products.cost_inr per pack: net and gross by product; mirror-image corrections across the two buildings are one event (Rule 5).",
         joins=[J(PR, [[c(SC, "sku"), c(PR, "sku")]])], where=[isin(c(SC, "sku"), ATTA)], group_by=[c(SC, "sku"), c(PR, "cost_inr")]))

P["Q088"] = multi(
    plan(DCA, [S("sku", c(DCA, "sku")), S("slot", c(DCA, "slot")), S("adjusted_ts", c(DCA, "adjusted_ts")), S("cases", c(DCA, "cases")), S("units", c(DCA, "units")), S("reason", c(DCA, "reason"))], "ontology",
         "Warehouse count corrections (cases, signed) to pair with store corrections of the same product family, opposite sign, within 15% and 7 days (Rule 5).",
         order_by=[OB("adjusted_ts")]),
    plan(SC, [S("sku", c(SC, "sku")), S("count_ts", c(SC, "count_ts")), S("adjustment_packs", c(SC, "adjustment")), S("case_units", c(PR, "case_units")),
              S("adjustment_cases", op("/", c(SC, "adjustment"), c(PR, "case_units"))), S("trigger", c(SC, "trigger"))], "ontology",
         "Store count corrections converted to cases (packs / case_units), the other side of the mirror-image pairs.",
         joins=[J(PR, [[c(SC, "sku"), c(PR, "sku")]])], where=[ne(c(SC, "adjustment"), 0)], order_by=[OB("count_ts")]))

P["Q089"] = plan(GR, [S("grn_id", c(GR, "grn_id")), S("line", c(GR, "line")), S("received_ts", c(GR, "received_ts")), S("sku_booked", c(GR, "sku_booked")), S("asn_sku", c(GR, "asn_sku")),
                      S("units_booked", c(GR, "units_booked")), S("count_ts", c(SC, "count_ts")), S("adjustment", c(SC, "adjustment")),
                      S("days_after", db(c(GR, "received_ts"), c(SC, "count_ts")))], "ontology",
    "Receipts followed within 7 days by a store count of the booked product that found less than the book (negative adjustment); the earliest count per receipt is its next count.",
    joins=[J(SC, [[c(GR, "sku_booked"), c(SC, "sku")]])],
    where=[cmp("<", c(GR, "received_ts"), c(SC, "count_ts")), cmp("<=", db(c(GR, "received_ts"), c(SC, "count_ts")), 7), cmp("<", c(SC, "adjustment"), 0)],
    order_by=[OB("received_ts"), OB("count_ts")], limit=200)

P["Q090"] = multi(
    audits(A5, "2026-06-19", "2026-06-26", "knowledge", "Shelf audits of 5 kg atta 19-26 June; the cause is not recorded (cause), only evidence."),
    book(A5, "2026-06-19", "2026-06-26", "knowledge", "Closing book stock of 5 kg atta 19-26 June (a belief, Rule 1)."),
    plan(GR, [S("received_ts", c(GR, "received_ts")), S("shipment_id", c(GR, "shipment_id")), S("line", c(GR, "line")), S("sscc", c(GR, "sscc")),
              S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")), S("units_booked", c(GR, "units_booked"))], "knowledge",
         "Goods receipts touching 5 kg atta 15-26 June: what was booked versus what the notice said.",
         where=[OR(eq(c(GR, "sku_booked"), A5), eq(c(GR, "asn_sku"), A5)), btw(day(c(GR, "received_ts")), "2026-06-15", "2026-06-26")], order_by=[OB("received_ts")]),
    plan(DCA, [S("sku", c(DCA, "sku")), S("slot", c(DCA, "slot")), S("adjusted_ts", c(DCA, "adjusted_ts")), S("cases", c(DCA, "cases")), S("reason", c(DCA, "reason"))], "knowledge",
         "Warehouse atta adjustments 23-25 June (slot count variances) as evidence of a pick or slot mix-up.",
         where=[isin(c(DCA, "sku"), ATTA), btw(day(c(DCA, "adjusted_ts")), "2026-06-23", "2026-06-26")], order_by=[OB("adjusted_ts")]))

P["Q091"] = multi(
    sc_list(ATTA, "knowledge", "Store count corrections of atta; theft is not recorded as a cause, and a shortfall may mirror a warehouse correction (Rule 5)."),
    plan(DCA, [S("sku", c(DCA, "sku")), S("slot", c(DCA, "slot")), S("adjusted_ts", c(DCA, "adjusted_ts")), S("cases", c(DCA, "cases")), S("units", c(DCA, "units")), S("reason", c(DCA, "reason"))], "knowledge",
         "Warehouse atta corrections, to test whether the store's missing 5 kg atta is a mirror of a warehouse surplus rather than theft.",
         where=[isin(c(DCA, "sku"), ATTA)], order_by=[OB("adjusted_ts")]),
    plan(GR, [S("received_ts", c(GR, "received_ts")), S("shipment_id", c(GR, "shipment_id")), S("line", c(GR, "line")), S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")), S("units_booked", c(GR, "units_booked"))], "knowledge",
         "Receipts where booked atta differs from the notice, a recorded alternative to theft.",
         where=[OR(isin(c(GR, "sku_booked"), ATTA), isin(c(GR, "asn_sku"), ATTA))], order_by=[OB("received_ts")]))

P["Q092"] = multi(
    hourly_sales(A5, "2026-06-23", "knowledge", "5 kg atta till sales by hour on Tue 23 June up to 20:00; the reason sales stopped is not recorded (cause)."),
    plan(GR, [S("received_ts", c(GR, "received_ts")), S("shipment_id", c(GR, "shipment_id")), S("line", c(GR, "line")), S("sscc", c(GR, "sscc")),
              S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")), S("units_booked", c(GR, "units_booked"))], "ontology",
         "Receipts of 5 kg atta booked 19-23 June: the shipment and line the books believe brought it.",
         where=[OR(eq(c(GR, "sku_booked"), A5), eq(c(GR, "asn_sku"), A5)), btw(day(c(GR, "received_ts")), "2026-06-19", "2026-06-23")], order_by=[OB("received_ts")]),
    plan(SNL, [S("shipment_id", c(SNL, "shipment_id")), S("line", c(SNL, "line")), S("sscc", c(SNL, "sscc")), S("notice_sku", c(SNL, "sku")), S("gtin", c(SNL, "gtin")),
               S("sku_of_gtin", c(PR, "sku")), S("name_of_gtin", c(PR, "name")), S("cases", c(SNL, "cases")), S("units", c(SNL, "units"))], "ontology",
         "Notice lines where the sku or the pack code (gtin) is 5 kg atta, with the product the gtin really belongs to (Rule 7: match on the pack code).",
         joins=[J(PR, [[c(SNL, "gtin"), c(PR, "gtin")]])], where=[OR(eq(c(SNL, "sku"), A5), eq(c(PR, "sku"), A5))], order_by=[OB("shipment_id")]),
    plan(AUD, [S("sku", c(AUD, "sku")), S("audit_ts", c(AUD, "audit_ts")), S("status", c(AUD, "status"))], "ontology",
         "11:00 shelf audit of atta on 23 June (on-shelf availability).",
         where=[isin(c(AUD, "sku"), ATTA), eq(day(c(AUD, "audit_ts")), "2026-06-23")]))

P["Q093"] = multi(
    plan(FC_T, [S("forecast_units", agg("sum", c(FC_T, "forecast_units_per_day")))], "knowledge",
         "Premise check: June forecast units of 5 kg atta; demand is not recorded (forecast_vs_demand), so the 13% can only be measured against sales.",
         where=[eq(c(FC_T, "sku"), A5), btw(c(FC_T, "date"), *JUNE)]),
    plan(DS, [S("units_sold", agg("sum", c(DS, "units_sold")))], "knowledge",
         "June recorded 5 kg atta sales; sales understate demand on empty-shelf days, so tuning to sales would chase the stock-out (Rule 4).", where=ds_june(A5)),
    audits(A5, *JUNE, "knowledge", "June shelf audits of 5 kg atta: empty days where sales are not demand."))

P["Q094"] = multi(
    plan(FC_T, [S("date", c(FC_T, "date")), S("book_on_hand", c(FC_T, "book_on_hand")), S("forecast_units_per_day", c(FC_T, "forecast_units_per_day")),
                S("days_of_supply", op("/", c(FC_T, "book_on_hand"), c(FC_T, "forecast_units_per_day")))], "ontology",
         "Premise check: days of supply on 11 June = book on hand / forecast per day; book stock is a belief, not the shelf (Rule 1).",
         where=[eq(c(FC_T, "sku"), A5), eq(c(FC_T, "date"), "2026-06-11")]),
    hourly_sales(A5, "2026-06-11", "knowledge", "5 kg atta sales by hour on Thu 11 June: no afternoon sales while the books show stock is a shelf question (Rule 2); the cause is not recorded."),
    audits(A5, "2026-06-09", "2026-06-12", "knowledge", "Nearest shelf observations, 11:00 audits on 9 and 12 June."),
    book(A5, "2026-06-10", "2026-06-11", "knowledge", "Closing book stock of 5 kg atta on 10-11 June."))

P["Q095"] = multi(
    sc_list([TM], "knowledge", "Premise check: toned milk stock counts and their adjustments (is 55 missing?); no record identifies a cashier or shoplifter (person_identity, cause)."),
    plan(WO, [S("reason", c(WO, "reason")), S("units", agg("sum", c(WO, "units")))], "knowledge",
         "Toned milk write-offs in June: recorded losses that can explain a count gap without theft.",
         where=[eq(c(WO, "sku"), TM), btw(c(WO, "date"), *JUNE)], group_by=[c(WO, "reason")]))

P["Q096"] = multi(
    plan(DS, [S("units_sold", agg("sum", c(DS, "units_sold"))), S("revenue_inr", agg("sum", c(DS, "revenue_inr"))),
              S("cost_inr", c(PR, "cost_inr")), S("price_inr", c(PR, "price_inr")), S("cost_of_sales_inr", op("*", agg("sum", c(DS, "units_sold")), c(PR, "cost_inr")))], "knowledge",
         "Premise check: June toned milk revenue and cost at the single product cost (list_margin), for margin after waste.",
         joins=[J(PR, [[c(DS, "sku"), c(PR, "sku")]])], where=ds_june(TM), group_by=[c(PR, "cost_inr"), c(PR, "price_inr")]),
    plan(WO, [S("units", agg("sum", c(WO, "units"))), S("cost_inr", c(PR, "cost_inr")), S("waste_at_cost_inr", op("*", agg("sum", c(WO, "units")), c(PR, "cost_inr")))], "knowledge",
         "June toned milk write-offs valued at cost (waste side of margin after waste, Rule 6).",
         joins=[J(PR, [[c(WO, "sku"), c(PR, "sku")]])], where=[eq(c(WO, "sku"), TM), btw(c(WO, "date"), *JUNE)], group_by=[c(PR, "cost_inr")]),
    plan(AUD, [S("status", c(AUD, "status")), S("audits", agg("count"))], "knowledge",
         "June toned milk shelf audits; shoppers who leave without milk are not in the till records (absent_event), so the extra walk-outs cannot be counted.",
         where=[eq(c(AUD, "sku"), TM), btw(day(c(AUD, "audit_ts")), *JUNE)], group_by=[c(AUD, "status")]),
    plan(FC_T, [S("ordered_units", agg("sum", c(FC_T, "ordered_units"))), S("forecast_units", agg("sum", c(FC_T, "forecast_units_per_day")))], "knowledge",
         "June toned milk ordered units, the order a 5% cut would apply to.",
         where=[eq(c(FC_T, "sku"), TM), btw(c(FC_T, "date"), *JUNE)]))

P["Q097"] = multi(
    plan(SH, [S("shipment_id", c(SH, "shipment_id")), S("slot_start", c(SH, "slot_start")), S("slot_end", c(SH, "slot_end")), S("arrived_ts", c(SH, "arrived_ts"))], "ontology",
         "Premise check: 22 June shipments, on time = arrived_ts between slot_start and slot_end (OTIF on-time part).",
         where=[eq(day(c(SH, "arrived_ts")), "2026-06-22")]),
    plan(GR, [S("shipment_id", c(GR, "shipment_id")), S("line", c(GR, "line")), S("sscc", c(GR, "sscc")), S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")),
              S("units_booked", c(GR, "units_booked")), S("gtin_on_notice", c(SNL, "gtin")), S("sku_of_gtin", c(PR, "sku"))], "ontology",
         "Premise check: 22 June receipts with the pack code from the notice line of the same pallet (Rule 7); 'zero discrepancies' on the receipt only compares pallet labels with the notice.",
         joins=[J(SNL, [[c(GR, "sscc"), c(SNL, "sscc")]], "left"), J(PR, [[c(SNL, "gtin"), c(PR, "gtin")]], "left")],
         where=[eq(day(c(GR, "received_ts")), "2026-06-22")], order_by=[OB("shipment_id")]),
    sc_list([A5], "knowledge", "Premise check: 5 kg atta store counts (is 63 missing?); no record identifies a person who stole (person_identity, cause)."))

json.dump(P, open("/tmp/moe/plans-opus-b1-part2.json", "w"), indent=1)
print(len(P))
