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

P["Q001"] = multi(
    audits(A5, *JUNE, "knowledge", "No record holds a shopper who left without buying (absent_event, shopper_count); this shows the 11:00 shelf audits of 5 kg atta in June, the recorded evidence of when it was missing."),
    daily(A5, *JUNE, "knowledge", "Recorded daily sales of 5 kg atta in June; shoppers who did not buy are not recorded, so only days of zero or low sales can be pointed to."))

P["Q002"] = multi(
    daily(A5, *JUNE, "knowledge", "Lost sales are not recorded (Rule 3); recorded daily units of 5 kg atta in June are the base for an estimate, e.g. normal daily rate times the days the shelf was empty."),
    audits(A5, *JUNE, "knowledge", "Shelf audits of 5 kg atta in June (on-shelf availability) show when the shelf was empty; lost sales themselves are not recorded."))

P["Q003"] = multi(
    daily(TM, *JUNE, "knowledge", "Demand is not recorded (Rule 3); recorded daily sales of toned milk 500 ml in June are the base for an estimate of unconstrained sales."),
    audits(TM, *JUNE, "knowledge", "Shelf audits of toned milk in June show the stock-out snapshots; sales lost on those days are not recorded and must be estimated."))

P["Q004"] = multi(
    audits(TM, *JUNE, "knowledge", "Days toned milk was seen empty at the 11:00 audit; no record links a shopper to a substitute purchase (absent_event, person_identity).", only_empty=True),
    plan(DS, [S("date", c(DS, "date")), S("sku", c(DS, "sku")), S("units_sold", c(DS, "units_sold"))], "knowledge",
         "Daily sales of the other milk pouch (full cream 500 ml) and curd in June, to compare on empty days; substitution by a shopper is not recorded, only these sales.",
         where=[isin(c(DS, "sku"), [FC, "CURD-500G"]), btw(c(DS, "date"), *JUNE)], order_by=[OB("date"), OB("sku")]))

P["Q005"] = plan(PAY, [S("day", day(c(PAY, "ts"))), S("bills", agg("count_distinct", c(PAY, "bill_id")))], "knowledge",
    "Visitors are not recorded (shopper_count); bills per day in June from approved payments are the nearest stand-in, and a visitor who did not buy is not counted.",
    where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)], group_by=[day(c(PAY, "ts"))], order_by=[OB("day")])

P["Q006"] = plan(PAY, [S("till_status", c(PAY, "till_status")), S("attempts", agg("count")), S("bills", agg("count_distinct", c(PAY, "bill_id")))], "knowledge",
    "Abandoned baskets are not recorded (absent_event); every June bill has one approved payment, so this shows only payment attempts by till status, the recorded failed or declined tries.",
    where=[btw(day(c(PAY, "ts")), *JUNE)], group_by=[c(PAY, "till_status")])

P["Q007"] = plan(PAY, [S("bill_id", c(PAY, "bill_id")), S("ts", c(PAY, "ts")), S("amount_inr", c(PAY, "amount_inr"))], "knowledge",
    "No table identifies a customer (person_identity); the largest June bills from approved payments stand in for spend (basket_value), one checkout each, not one customer.",
    where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)], order_by=[OB("amount_inr", "desc")], limit=20)

P["Q008"] = cannot("No table identifies a customer or links bills to a shopper (person_identity), so repeat visits and churn cannot be measured.")

def triple(a):
    return plan(POS, [S("bill_id", c(POS, "bill_id")), S("items_of_the_three", agg("count_distinct", c(POS, "sku_scanned")))], "knowledge",
        f"Bills (stand-in for shoppers, no customer identity) whose till lines hold {a}, sunflower oil 1 L and toor dal 1 kg together, May-June till lines.",
        where=[isin(c(POS, "sku_scanned"), [a, "OIL-SUN-1L", "DAL-TOOR-1KG"])], group_by=[c(POS, "bill_id")],
        having=[cmp("=", R("items_of_the_three"), 3)], order_by=[OB("bill_id")], limit=200)
P["Q009"] = multi(triple(A5), triple(A1), triple(A10))

P["Q010"] = plan("customer-complaints-june", [S("kind", c("customer-complaints-june", "kind")), S("complaints", agg("count")), S("amount_inr", agg("sum", c("customer-complaints-june", "amount_inr")))], "knowledge",
    "Satisfaction is not recorded; the only customer-voice record is June complaints about debits, counted here by kind.",
    group_by=[c("customer-complaints-june", "kind")])

P["Q011"] = cannot("The records cover only eleven staple products (atta, rice, dal, oil, sugar, milk, curd, bread); there is no snacks category (external).")

P["Q012"] = plan(POS, [S("sku", c(POS, "sku_scanned")), S("first_sale", agg("min", c(POS, "bill_ts"))), S("last_sale", agg("max", c(POS, "bill_ts"))), S("units", agg("sum", c(POS, "qty")))], "knowledge",
    "Checks the premise: first and last till sale of each of the eleven followed products, 4 May-28 June; no launch is recorded, and products outside the eleven are not in the records.",
    group_by=[c(POS, "sku_scanned")], order_by=[OB("first_sale", "desc")])

P["Q013"] = plan(DS, [S("sku", c(DS, "sku")), S("units", agg("sum", c(DS, "units_sold"))), S("revenue_inr", agg("sum", c(DS, "revenue_inr")))], "knowledge",
    "Range decisions need data on products not stocked (external); this shows June units and revenue of the eleven followed products only.",
    where=[btw(c(DS, "date"), *JUNE)], group_by=[c(DS, "sku")], order_by=[OB("revenue_inr", "desc")])

P["Q014"] = cannot("Queue times are not recorded: the tills record only payment attempt times, not when a shopper joined the queue.")
P["Q015"] = cannot("Diwali 2026 is in the future; the forecasts cover only June 2026 per product, and nothing forecasts store sales at Diwali.")

P["Q016"] = plan(DS, [S("units", agg("sum", c(DS, "units_sold"))), S("days", agg("count_distinct", c(DS, "date")))], "schema",
    "Sum of units_sold of 5 kg atta in daily sales for June (data runs 1-28 June).", where=ds_june(A5))

P["Q017"] = cannot("No table records a shopper's age or gender (person_identity).")
P["Q018"] = cannot("Requests to staff for products not stocked are not recorded (absent_event, external).")

P["Q019"] = multi(
    daily(TM, *JUNE, "knowledge", "Daily sales of toned milk in June show the days sales fell; the cause is not recorded (cause)."),
    audits(TM, *JUNE, "knowledge", "Shelf audits of toned milk in June: an empty shelf is recorded evidence, not a recorded cause."),
    plan(WO, [S("date", c(WO, "date")), S("reason", c(WO, "reason")), S("units", c(WO, "units"))], "knowledge",
         "Write-offs of toned milk in June, recorded evidence alongside the sales dips; no record states why sales fell.",
         where=[eq(c(WO, "sku"), TM), btw(c(WO, "date"), *JUNE)], order_by=[OB("date")]),
    plan(FD, [S("delivery_ts", c(FD, "delivery_ts")), S("route", c(FD, "route")), S("units", c(FD, "units")), S("use_by", c(FD, "use_by"))], "knowledge",
         "Fresh deliveries of toned milk in June, to set against the low-sales days; the cause itself is not recorded.",
         where=[eq(c(FD, "sku"), TM), btw(day(c(FD, "delivery_ts")), *JUNE)], order_by=[OB("delivery_ts")]))

P["Q020"] = cannot("No home-delivery or online orders are recorded; store orders are replenishment orders to the warehouse, not customer orders.")

P["Q021"] = cannot("No records cover June 2025: daily sales cover June 2026 and till lines start 4 May 2026, so there is no year-earlier figure to compare with.")

P["Q022"] = plan(POS, [S("revenue_inr", agg("sum", c(POS, "line_amount"))), S("units", agg("sum", c(POS, "qty"))), S("bills", agg("count_distinct", c(POS, "bill_id"))), S("first_day", agg("min", day(c(POS, "bill_ts")))), S("last_day", agg("max", day(c(POS, "bill_ts"))))], "knowledge",
    "There are no payments before June, so May store takings are not recorded; this sums May till lines of the eleven followed items only (from 4 May), not the whole store.",
    where=[btw(day(c(POS, "bill_ts")), *MAY)])

P["Q023"] = plan(DS, [S("revenue_inr", agg("sum", c(DS, "revenue_inr")))], "schema",
    "Sum of revenue_inr of 5 kg atta in daily sales for June (1-28 June).", where=ds_june(A5))

P["Q024"] = plan(POS, [S("bills", agg("count_distinct", c(POS, "bill_id")))], "schema",
    "Distinct bills in till lines 4-31 May; till lines hold only the eleven followed items, so bills without any of them are not counted.",
    where=[btw(day(c(POS, "bill_ts")), "2026-05-04", "2026-05-31")])

P["Q025"] = cannot("No records cover March 2026: till lines start on 4 May 2026 and payments on 1 June 2026.")

P["Q026"] = multi(
    plan(PAY, [S("avg_bill_inr", agg("avg", c(PAY, "amount_inr"))), S("bills", agg("count_distinct", c(PAY, "bill_id")))], "schema",
         "June average bill value from approved payments (Bills and takings definition: one approved payment per bill).",
         where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)]),
    plan(POS, [S("followed_items_inr_per_bill", op("/", agg("sum", c(POS, "line_amount")), agg("count_distinct", c(POS, "bill_id")))), S("bills", agg("count_distinct", c(POS, "bill_id")))], "knowledge",
         "May has no payments, so May bill values are not recorded; this is the average per bill of the eleven followed items' till lines (4-31 May), a partial stand-in.",
         where=[btw(day(c(POS, "bill_ts")), *MAY)]))

P["Q027"] = plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "schema",
    "Sum of units_sold in June daily sales; per the Sales definition this covers only the eleven followed items, not the whole store.",
    where=[btw(c(DS, "date"), *JUNE)])

P["Q028"] = plan(DS, [S("days", agg("count_distinct", c(DS, "date")))], "schema",
    "Days in June (1-28) when 5 kg atta units_sold exceeded 20.", where=ds_june(A5) + [cmp(">", c(DS, "units_sold"), 20)])

P["Q029"] = cannot("No records cover 1 May 2026: till lines start on 4 May 2026 and payments on 1 June 2026.")
P["Q030"] = cannot("July 2026 is in the future and no record forecasts bills; the forecasts are per product units for June only.")

P["Q031"] = multi(
    plan(POS, [S("units", agg("sum", c(POS, "qty"))), S("days_with_sales", agg("count_distinct", day(c(POS, "bill_ts")))), S("first_day", agg("min", day(c(POS, "bill_ts"))))], "schema",
         "May: 5 kg atta units on till lines (data from 4 May, so 28 days); average per day = units / 28.",
         where=[eq(c(POS, "sku_scanned"), A5), btw(day(c(POS, "bill_ts")), *MAY)]),
    plan(DS, [S("avg_units_per_day", agg("avg", c(DS, "units_sold"))), S("units", agg("sum", c(DS, "units_sold"))), S("days", agg("count_distinct", c(DS, "date")))], "schema",
         "June: average daily units_sold of 5 kg atta in daily sales (1-28 June).", where=ds_june(A5)))

P["Q032"] = plan(PAY, [S("bills", agg("count_distinct", c(PAY, "bill_id")))], "schema",
    "June bills counted from approved payments (Bills and takings definition).",
    where=[eq(c(PAY, "till_status"), "approved"), btw(day(c(PAY, "ts")), *JUNE)])

P["Q033"] = plan(DS, [S("date", c(DS, "date")), S("revenue_inr", c(DS, "revenue_inr"))], "schema",
    "Lowest daily revenue_inr of sugar 1 kg in June daily sales, with its date.", where=ds_june("SUGAR-1KG"),
    order_by=[OB("revenue_inr", "asc")], limit=3)

P["Q034"] = multi(
    plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "schema", "Total units of sugar 1 kg sold in June (1-28 June).", where=ds_june("SUGAR-1KG")),
    daily("SUGAR-1KG", *JUNE, "knowledge", "Daily sugar sales in June, to check the premise that sales fell in the last week; the cause is not recorded (cause)."),
    audits("SUGAR-1KG", *JUNE, "knowledge", "Shelf audits of sugar in June as evidence of an empty shelf; no record states why sales fell."),
    book("SUGAR-1KG", *JUNE, "knowledge", "Closing book stock of sugar in June (a belief, Rule 1) as further evidence; the cause is not recorded."))

P["Q035"] = multi(
    plan(AUD, [S("sku", c(AUD, "sku")), S("status", c(AUD, "status")), S("audits", agg("count"))], "knowledge",
         "Whether to stock more is a decision not recorded; this gives June on-shelf availability of the two milk pouches (share of 11:00 audits 'on shelf').",
         where=[isin(c(AUD, "sku"), [TM, FC]), btw(day(c(AUD, "audit_ts")), *JUNE)], group_by=[c(AUD, "sku"), c(AUD, "status")]),
    plan(WO, [S("sku", c(WO, "sku")), S("reason", c(WO, "reason")), S("units", agg("sum", c(WO, "units")))], "knowledge",
         "June write-offs of the milk pouches by reason (waste and empty shelf are one decision, Rule 6).",
         where=[isin(c(WO, "sku"), [TM, FC]), btw(c(WO, "date"), *JUNE)], group_by=[c(WO, "sku"), c(WO, "reason")]),
    plan(DS, [S("sku", c(DS, "sku")), S("units", agg("sum", c(DS, "units_sold")))], "knowledge",
         "June sales of the milk pouches; demand beyond sales is not recorded.",
         where=[isin(c(DS, "sku"), [TM, FC]), btw(c(DS, "date"), *JUNE)], group_by=[c(DS, "sku")]))

P["Q036"] = plan(POS, [S("units_per_bill", op("/", agg("sum", c(POS, "qty")), agg("count_distinct", c(POS, "bill_id")))),
                       S("lines_per_bill", op("/", agg("count"), agg("count_distinct", c(POS, "bill_id")))),
                       S("inr_per_bill", op("/", agg("sum", c(POS, "line_amount")), agg("count_distinct", c(POS, "bill_id")))),
                       S("bills", agg("count_distinct", c(POS, "bill_id")))], "knowledge",
    "Average units, lines and rupees per bill on till lines 4 May-28 June; till lines hold only the eleven followed items, so this is the basket of those items only (basket_value), not the full basket.",
    where=[btw(day(c(POS, "bill_ts")), "2026-05-04", "2026-06-28")])

P["Q037"] = plan(DS, [S("avg_units_per_day", agg("avg", c(DS, "units_sold"))), S("days", agg("count_distinct", c(DS, "date")))], "schema",
    "Average daily units_sold of white bread 400 g in June daily sales (1-28 June).", where=ds_june("BREAD-WHITE-400G"))

P["Q038"] = multi(
    plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "schema", "5 kg atta units sold in June (1-28 June).", where=ds_june(A5)),
    plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "schema", "5 kg atta units sold in the week of 8 June (Mon 8-Sun 14 June).",
         where=[eq(c(DS, "sku"), A5), btw(c(DS, "date"), "2026-06-08", "2026-06-14")]))

def wk(lo, hi, label):
    return plan(DS, [S("sku", c(DS, "sku")), S("name", c(PR, "name")), S("units", agg("sum", c(DS, "units_sold")))], "ontology",
        f"Units sold per warehouse-flow (flow = DC) product in {label}; compare with the other week to find drops of more than half.",
        joins=[J(PR, [[c(DS, "sku"), c(PR, "sku")]])],
        where=[eq(c(PR, "flow"), "DC"), btw(c(DS, "date"), lo, hi)], group_by=[c(DS, "sku"), c(PR, "name")], order_by=[OB("sku")])
P["Q039"] = multi(wk("2026-06-01", "2026-06-07", "week 1 (1-7 June)"), wk("2026-06-08", "2026-06-14", "week 2 (8-14 June)"))

P["Q040"] = multi(
    daily(A5, "2026-06-01", "2026-06-14", "knowledge", "Daily 5 kg atta sales 1-14 June, to check the fall in the week of 8 June; the cause is not recorded (cause)."),
    audits(A5, "2026-06-01", "2026-06-14", "knowledge", "Shelf audits of 5 kg atta 1-14 June: whether the shelf was seen empty (on-shelf availability)."),
    book(A5, "2026-06-01", "2026-06-14", "knowledge", "Closing book stock of 5 kg atta 1-14 June; book stock is a belief, so stock on the books with no sales points to the shelf (Rule 2)."),
    plan(GR, [S("received_ts", c(GR, "received_ts")), S("shipment_id", c(GR, "shipment_id")), S("line", c(GR, "line")), S("asn_sku", c(GR, "asn_sku")), S("sku_booked", c(GR, "sku_booked")), S("units_booked", c(GR, "units_booked"))], "knowledge",
         "Goods receipts touching 5 kg atta 1-14 June, booked or noticed, as evidence of what arrived; no record states why sales fell.",
         where=[OR(eq(c(GR, "sku_booked"), A5), eq(c(GR, "asn_sku"), A5)), btw(day(c(GR, "received_ts")), "2026-06-01", "2026-06-14")], order_by=[OB("received_ts")]))

P["Q041"] = plan(POS, [S("day", day(c(POS, "bill_ts"))), S("sku", c(POS, "sku_scanned")), S("units", agg("sum", c(POS, "qty")))], "knowledge",
    "Daily units of 5 kg and 1 kg atta on till lines 4 May-28 June; no record links a shopper across bills (person_identity), so switching can only be read from the two products' sales trends.",
    where=[isin(c(POS, "sku_scanned"), [A5, A1])], group_by=[day(c(POS, "bill_ts")), c(POS, "sku_scanned")], order_by=[OB("day"), OB("sku")], limit=200)

P["Q042"] = multi(
    daily(A5, *JUNE, "knowledge", "Demand is not recorded (Rule 3); recorded daily sales of 5 kg atta in June are a floor on demand, lower on days the shelf was empty."),
    audits(A5, *JUNE, "knowledge", "Shelf audits of 5 kg atta in June mark the days sales understate demand."))

P["Q043"] = multi(
    daily(A5, "2026-06-23", "2026-06-26", "knowledge", "Recorded 5 kg atta sales 23-26 June; lost sales are not recorded (Rule 3) and must be estimated."),
    audits(A5, "2026-06-23", "2026-06-26", "knowledge", "Shelf audits of 5 kg atta 23-26 June (11:00 on Tue 23 and Fri 26) confirm when the shelf was empty."),
    plan(DS, [S("avg_units_per_day", agg("avg", c(DS, "units_sold"))), S("days", agg("count_distinct", c(DS, "date")))], "knowledge",
         "Stand-in demand rate: average daily 5 kg atta sales 1-22 June; times the empty days 23-26 June gives an estimate of bags wanted and not found.",
         where=[eq(c(DS, "sku"), A5), btw(c(DS, "date"), "2026-06-01", "2026-06-22")]),
    plan(FC_T, [S("date", c(FC_T, "date")), S("forecast_units_per_day", c(FC_T, "forecast_units_per_day"))], "knowledge",
         "Forecast units per day for 5 kg atta 23-26 June, a second stand-in for demand (forecast is the 28-day mean of sales).",
         where=[eq(c(FC_T, "sku"), A5), btw(c(FC_T, "date"), "2026-06-23", "2026-06-26")], order_by=[OB("date")]))

P["Q044"] = multi(
    plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "knowledge", "Premise check: 5 kg atta units in week 1 (1-7 June), to compare with the week of 8 June.",
         where=[eq(c(DS, "sku"), A5), btw(c(DS, "date"), "2026-06-01", "2026-06-07")]),
    plan(DS, [S("units", agg("sum", c(DS, "units_sold")))], "knowledge", "Premise check: 5 kg atta units in the week of 8 June (8-14 June).",
         where=[eq(c(DS, "sku"), A5), btw(c(DS, "date"), "2026-06-08", "2026-06-14")]),
    book(A5, "2026-06-08", "2026-06-14", "knowledge", "Premise check: closing book stock of 5 kg atta 8-14 June; books are a belief (Rule 1), stock with no sales means look at the shelf (Rule 2)."),
    audits(A5, "2026-06-01", "2026-06-14", "knowledge", "Shelf audits of 5 kg atta 1-14 June: whether the shelf, not demand, explains the drop; shelf space is not recorded, so no reallocation can be sized from the records."))

P["Q045"] = multi(
    audits(A5, *JUNE, "knowledge", "No table records shoppers who walked out without 5 kg atta (absent_event); the nearest evidence is the June 11:00 shelf audits showing when it was empty.", only_empty=True),
    daily(A5, *JUNE, "knowledge", "Recorded daily 5 kg atta sales in June; walk-outs are not recorded in any table."))

P["Q046"] = cannot("No records cover June 2023: the sales records cover May-June 2026 only.")

P["Q047"] = multi(
    plan(PR, [S("sku", c(PR, "sku")), S("name", c(PR, "name")), S("flow", c(PR, "flow"))], "schema", "Each product's flow, DC (warehouse) or DSD (direct delivery).",
         order_by=[OB("flow"), OB("sku")]),
    plan(DS, [S("flow", c(PR, "flow")), S("revenue_inr", agg("sum", c(DS, "revenue_inr")))], "ontology",
         "June revenue (eleven followed items, daily sales) by flow; each flow's share = its revenue / the total of both rows.",
         joins=[J(PR, [[c(DS, "sku"), c(PR, "sku")]])], where=[btw(c(DS, "date"), *JUNE)], group_by=[c(PR, "flow")]))

P["Q048"] = multi(
    plan(POS, [S("sku", c(POS, "sku_scanned")), S("bills", agg("count_distinct", c(POS, "bill_id")))], "schema",
         "Bills in till lines with 5 kg atta and bills with toor dal 1 kg (each count).",
         where=[isin(c(POS, "sku_scanned"), [A5, "DAL-TOOR-1KG"])], group_by=[c(POS, "sku_scanned")]),
    plan(POS, [S("bills_with_either", agg("count_distinct", c(POS, "bill_id")))], "schema",
         "Bills with 5 kg atta or toor dal; bills with both = atta bills + dal bills - bills with either.",
         where=[isin(c(POS, "sku_scanned"), [A5, "DAL-TOOR-1KG"])]),
    plan(POS, [S("bill_id", c(POS, "bill_id")), S("skus", agg("count_distinct", c(POS, "sku_scanned")))], "schema",
         "List of bills holding both 5 kg atta and toor dal 1 kg on till lines.",
         where=[isin(c(POS, "sku_scanned"), [A5, "DAL-TOOR-1KG"])], group_by=[c(POS, "bill_id")],
         having=[cmp("=", R("skus"), 2)], order_by=[OB("bill_id")], limit=200))

json.dump(P, open("/tmp/moe/plans-opus-b1-part1.json", "w"), indent=1)
print(len(P))
