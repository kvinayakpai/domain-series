import json
P = {}
def c(x): return {"col": x}
def L(v): return {"lit": v}
def eq(a, b): return {"op": "=", "args": [a, b]}
def ne(a, b): return {"op": "!=", "args": [a, b]}
def gt(a, b): return {"op": ">", "args": [a, b]}
def ge(a, b): return {"op": ">=", "args": [a, b]}
def lt(a, b): return {"op": "<", "args": [a, b]}
def isin(a, vals): return {"op": "in", "arg": a, "values": vals}
def btw(a, lo, hi): return {"op": "between", "arg": a, "low": lo, "high": hi}
def isnull(a): return {"op": "is_null", "arg": a}
def notnull(a): return {"op": "not_null", "arg": a}
def OR(*a): return {"op": "or", "args": list(a)}
def AND(*a): return {"op": "and", "args": list(a)}
def agg(f, a="*"): return {"agg": f, "arg": a}
def fn(f, a): return {"fn": f, "arg": a}
def fn2(f, a, b): return {"fn": f, "args": [a, b]}
def op(o, a, b): return {"op": o, "args": [a, b]}
def S(name, e): return {"as": name, "expr": e}
def plan(frm, select, where=None, joins=None, group_by=None, having=None, order_by=None, limit=None, layer="schema", covers=""):
    p = {"from": frm}
    if joins: p["joins"] = joins
    if where: p["where"] = where
    if group_by: p["group_by"] = group_by
    p["select"] = select
    if having: p["having"] = having
    if order_by: p["order_by"] = order_by
    if limit: p["limit"] = limit
    p["layer"] = layer
    p["covers"] = covers
    return p
def J(t, pairs, typ="inner"): return {"table": t, "type": typ, "on": [[c(a), c(b)] for a, b in pairs]}
def ob(n, d="desc"): return {"by": n, "dir": d}
def multi(*ps): return {"plans": list(ps)}

PP = "pos-payments-june"; PSP = "psp-upi-report-june"; RF = "upi-refunds-june"; CC = "customer-complaints-june"
ST = "upi-settlements-june"; DS = "daily-sales-june"; PR = "products"; PL = "pos-lines-may-june"
JUNE_D = ("2026-06-01", "2026-06-30")
def pp(col): return c(PP + "." + col)
def psp(col): return c(PSP + "." + col)
def rf(col): return c(RF + "." + col)
def cc(col): return c(CC + "." + col)
def st(col): return c(ST + "." + col)
def ds(col): return c(DS + "." + col)
def pr(col): return c(PR + "." + col)
def pl(col): return c(PL + "." + col)
UPI = eq(pp("tender"), L("UPI"))
TIMEOUT = eq(pp("till_status"), L("failed: no response"))
APPROVED = eq(pp("till_status"), L("approved"))
JUNE_TS = lambda col: btw(fn("day", col), *JUNE_D)
COSTX = op("*", agg("sum", ds("units_sold")), agg("max", pr("cost_inr")))
ATTA = ["ATTA-WW-1KG", "ATTA-WW-5KG", "ATTA-WW-10KG"]

# extra debits: provider success with no approved till payment
def extra_debit_plan(extra_where=None, select=None, group_by=None, order_by=None, limit=None, refunds=False, layer="ontology", covers=""):
    joins = [J(PP, [(PSP + ".rrn", PP + ".rrn")], "left")]
    if refunds:
        joins.append(J(RF, [(PSP + ".rrn", RF + ".rrn")], "left"))
    where = [eq(psp("status"), L("success")), OR(isnull(pp("till_status")), ne(pp("till_status"), L("approved")))]
    where += extra_where or []
    return plan(PSP, select, where=where, joins=joins, group_by=group_by, order_by=order_by, limit=limit, layer=layer, covers=covers)

P["Q196"] = plan(RF, [S("refunds_completed", agg("count")), S("amount_inr", agg("sum", rf("amount_inr")))],
    where=[notnull(rf("completed_ts")), btw(fn("day", rf("completed_ts")), *JUNE_D)],
    covers="UPI refunds with a completed_ts in June 2026 (upi-refunds-june).")
P["Q197"] = plan(PP, [S("upi_attempts", agg("count")), S("upi_bills", agg("count_distinct", pp("bill_id")))],
    where=[UPI, JUNE_TS(pp("ts"))], covers="All UPI payment attempts at the tills in June (every till_status), with the number of bills they belong to.")
P["Q198"] = plan(PP, [S("upi_timeouts", agg("count")), S("timeouts_with_rrn", agg("count", pp("rrn")))],
    where=[UPI, TIMEOUT], covers="UPI attempts with till_status 'failed: no response'; count of rrn shows how many carry an RRN (expected none).")
P["Q199"] = extra_debit_plan(
    select=[S("rrn", psp("rrn")), S("amount_inr", psp("amount_inr")), S("initiated_ts", psp("initiated_ts")), S("status_ts", psp("status_ts")),
            S("till_bill_id", pp("bill_id")), S("till_status", pp("till_status"))],
    order_by=[ob("initiated_ts", "asc")], limit=200,
    covers="Extra debit definition: provider 'success' rows whose rrn has no approved till payment (no till row, or a till row not approved); timeouts carry no rrn so show no till bill.")
P["Q200"] = multi(
    plan(PP, [S("day", fn("day", pp("ts"))), S("hour", fn("hour", pp("ts"))), S("timeouts", agg("count"))],
         where=[UPI, TIMEOUT, JUNE_TS(pp("ts"))], group_by=[fn("day", pp("ts")), fn("hour", pp("ts"))],
         having=[ge(agg("count"), L(3))], order_by=[ob("timeouts")], limit=200,
         covers="Hours in June with 3 or more UPI timeouts ('failed: no response')."),
    plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count"))],
         where=[UPI, JUNE_TS(pp("ts"))], group_by=[pp("till_status")],
         covers="All June UPI attempts by till_status: the monthly timeout rate (timeouts / all UPI attempts) that the hourly counts are compared with (10x)."))
P["Q201"] = plan(PP, [S("upi_bills_over_2000", agg("count")), S("amount_inr", agg("sum", pp("amount_inr"))),
                      S("mdr_at_0_4pct_inr", op("*", agg("sum", pp("amount_inr")), L(0.004))),
                      S("largest_bill_inr", agg("max", pp("amount_inr"))),
                      S("largest_fee_inr", op("*", agg("max", pp("amount_inr")), L(0.004)))],
    where=[UPI, APPROVED, gt(pp("amount_inr"), L(2000)), JUNE_TS(pp("ts"))], layer="ontology",
    covers="Bills from approved UPI payments above Rs 2,000 in June, and 0.4% of their value; the largest single fee shows whether the Rs 300 cap (bills over Rs 75,000) ever applies.")
P["Q202"] = plan(PP, [S("bill_id", pp("bill_id")), S("provider_successes", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
    joins=[J(PSP, [(PP + ".rrn", PSP + ".rrn")])], where=[eq(psp("status"), L("success"))],
    group_by=[pp("bill_id")], having=[ge(agg("count"), L(3))], order_by=[ob("provider_successes")], limit=200, layer="knowledge",
    covers="Bills (a bill stands in for a customer; no customer identity is recorded) whose till attempts carry 3+ provider successes; timeouts have no rrn so debits after a timeout cannot be tied to a bill.")
P["Q203"] = extra_debit_plan(
    select=[S("extra_debits", agg("count")), S("bills_linked", agg("count_distinct", pp("bill_id"))), S("amount_inr", agg("sum", psp("amount_inr")))],
    covers="Extra debit definition: provider successes with no approved till payment in June; a bill stands in for a customer (no customer identity).")
W20 = lambda col: btw(col, "2026-06-20T18:20", "2026-06-20T19:50")
P["Q204"] = multi(
    plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count")), S("amount_inr", agg("sum", pp("amount_inr")))],
         where=[UPI, W20(pp("ts"))], group_by=[pp("till_status")], layer="knowledge",
         covers="UPI attempts at the tills 18:20-19:50 on 20 June by till_status (how many the tills gave up on); timeouts carry no rrn so they cannot be matched one to one."),
    extra_debit_plan(extra_where=[W20(psp("initiated_ts"))],
         select=[S("provider_status", psp("status")), S("debits", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
         group_by=[psp("status")], layer="knowledge",
         covers="Provider successes in the window with no approved till payment = late credits / debits the till never approved (extra debit definition)."),
    plan(PSP, [S("provider_status", psp("status")), S("transactions", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
         where=[W20(psp("initiated_ts"))], group_by=[psp("status")], layer="knowledge",
         covers="All provider transactions started 18:20-19:50 on 20 June by final status: success, returned (debited and returned), failed (never debited); the customer bank side is not recorded."))
P["Q205"] = multi(
    extra_debit_plan(extra_where=[btw(fn("day", psp("initiated_ts")), "2026-06-20", "2026-06-21")],
        select=[S("day", fn("day", psp("initiated_ts"))), S("extra_debits", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
        group_by=[fn("day", psp("initiated_ts"))], layer="knowledge",
        covers="Checks the 17: provider successes on 20-21 June with no approved till payment (credits with no bill to match). The reason for suspense is not recorded."),
    plan(ST, [S("settlement_date", st("settlement_date")), S("upi_credits", st("upi_credits")), S("gross_inr", st("gross_inr")), S("refunds_inr", st("refunds_inr"))],
        where=[btw(st("settlement_date"), "2026-06-20", "2026-06-23")], order_by=[ob("settlement_date", "asc")], layer="knowledge",
        covers="Settlements credited around 20-21 June; no suspense account or its cause is recorded."))
P["Q206"] = multi(
    plan(RF, [S("rrn", rf("rrn")), S("extra_debit_ts", psp("status_ts")), S("complaint_ts", cc("complaint_ts")), S("completed_ts", rf("completed_ts")),
              S("hours_from_extra_debit", fn2("hours_between", psp("status_ts"), rf("completed_ts"))),
              S("hours_from_complaint", fn2("hours_between", cc("complaint_ts"), rf("completed_ts")))],
         joins=[J(PSP, [(RF + ".rrn", PSP + ".rrn")]), J(CC, [(RF + ".rrn", CC + ".rrn")], "left")],
         order_by=[ob("hours_from_extra_debit", "asc")], limit=200, layer="knowledge",
         covers="Refund wait per refund on both clocks: from the extra debit (provider status_ts) and from the complaint (support view) to completed_ts; a bill stands in for a customer."),
    extra_debit_plan(extra_where=[OR(isnull(rf("refund_id")), isnull(rf("completed_ts")))], refunds=True,
         select=[S("unrefunded_extra_debits", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))], layer="knowledge",
         covers="Extra debits with no completed store refund by the end of the records (28 June); returns by the customer's own bank are not recorded beyond complaints."))
P["Q207"] = plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count"))], where=[UPI, JUNE_TS(pp("ts"))], group_by=[pp("till_status")],
    covers="June UPI attempts by till_status; technical failure rate = 'failed' + 'failed: no response' over all UPI attempts ('declined' is a business decline). No acceptable threshold is recorded.")
P["Q208"] = extra_debit_plan(extra_where=[isnull(rf("refund_id"))], refunds=True,
    select=[S("rrn", psp("rrn")), S("amount_inr", psp("amount_inr")), S("debited_ts", psp("status_ts")), S("till_bill_id", pp("bill_id"))],
    order_by=[ob("debited_ts", "asc")], limit=200, layer="knowledge",
    covers="Extra debits (provider success, no approved till payment) with no store refund yet, by RRN; the customer's identity and bank side are not recorded.")
P["Q209"] = multi(
    plan(PP, [S("approved_payments", agg("count")), S("bills", agg("count_distinct", pp("bill_id")))], where=[APPROVED, JUNE_TS(pp("ts"))],
         covers="Checks the premise: approved payments and distinct bills in June."),
    extra_debit_plan(select=[S("extra_debits", agg("count")), S("bills_linked", agg("count_distinct", pp("bill_id"))), S("amount_inr", agg("sum", psp("amount_inr")))],
         covers="Extra debit definition: one approved payment per bill does not rule out a second debit; provider successes with no approved till payment."))
def timeout_plans():
    return multi(
        plan(PP, [S("upi_timeouts", agg("count")), S("timeouts_with_rrn", agg("count", pp("rrn")))], where=[UPI, TIMEOUT, JUNE_TS(pp("ts"))],
             covers="Checks the premise: June UPI timeouts and how many carry an rrn (a timeout has no rrn, so an rrn join cannot reach them)."),
        plan(PSP, [S("provider_status", psp("status")), S("transactions", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
             joins=[J(PP, [(PSP + ".rrn", PP + ".rrn")], "left")], where=[isnull(pp("rrn"))], group_by=[psp("status")], layer="ontology",
             covers="Provider transactions whose rrn appears on no till attempt, by final status: the nearest record of what became of the timeouts (UPI's final status decides), not a one-to-one match."))
P["Q210"] = timeout_plans()
P["Q211"] = multi(
    plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count"))], where=[UPI, JUNE_TS(pp("ts"))], group_by=[pp("till_status")],
         covers="Checks the 0.76%: June UPI attempts by till_status (technical = failed + failed: no response, over all UPI attempts)."),
    plan(PP, [S("day", fn("day", pp("ts"))), S("hour", fn("hour", pp("ts"))), S("timeouts", agg("count"))],
         where=[UPI, TIMEOUT, JUNE_TS(pp("ts"))], group_by=[fn("day", pp("ts")), fn("hour", pp("ts"))], having=[ge(agg("count"), L(3))],
         order_by=[ob("timeouts")], limit=200, covers="Hours with 3+ UPI timeouts: incidents a monthly rate can hide."))
P["Q212"] = multi(
    extra_debit_plan(extra_where=[btw(fn("day", psp("initiated_ts")), "2026-06-20", "2026-06-21")], refunds=True,
        select=[S("day", fn("day", psp("initiated_ts"))), S("extra_debits", agg("count")), S("refunded", agg("count", rf("refund_id"))), S("amount_inr", agg("sum", psp("amount_inr")))],
        group_by=[fn("day", psp("initiated_ts"))], layer="knowledge",
        covers="Checks the 17: provider successes on 20-21 June with no approved till payment and whether refunded; they are customers' extra debits, not unclaimed revenue. The suspense reason and accounting rules are not recorded."),
    plan(ST, [S("settlement_date", st("settlement_date")), S("upi_credits", st("upi_credits")), S("gross_inr", st("gross_inr")), S("refunds_inr", st("refunds_inr"))],
        where=[btw(st("settlement_date"), "2026-06-20", "2026-06-23")], order_by=[ob("settlement_date", "asc")], layer="knowledge",
        covers="Settlements around 20-21 June; no suspense ledger is recorded."))
P["Q213"] = multi(
    plan(RF, [S("rrn", rf("rrn")), S("extra_debit_ts", psp("status_ts")), S("completed_ts", rf("completed_ts")),
              S("days_from_extra_debit", fn2("days_between", psp("status_ts"), rf("completed_ts"))),
              S("hours_from_extra_debit", fn2("hours_between", psp("status_ts"), rf("completed_ts")))],
         joins=[J(PSP, [(RF + ".rrn", PSP + ".rrn")])], order_by=[ob("hours_from_extra_debit", "desc")], limit=200, layer="ontology",
         covers="Refund wait (extra-debit clock: provider status_ts to completed_ts) for every June refund, longest first, to check the 5-day limit and the 3-day median."),
    extra_debit_plan(extra_where=[OR(isnull(rf("refund_id")), isnull(rf("completed_ts")))], refunds=True,
         select=[S("rrn", psp("rrn")), S("amount_inr", psp("amount_inr")), S("debited_ts", psp("status_ts"))], order_by=[ob("debited_ts", "asc")], limit=200,
         covers="Extra debits with no completed refund: these also count against a turnaround limit."))
P["Q214"] = plan(PP, [S("attempt", pp("attempt")), S("tender", pp("tender")), S("approved", agg("count"))], where=[APPROVED, JUNE_TS(pp("ts"))],
    group_by=[pp("attempt"), pp("tender")], order_by=[ob("approved")],
    covers="Approved attempts by attempt number and tender (attempts after the first are the retries); that the earlier attempt was a UPI failure is not checked within one table.")
P["Q215"] = plan(PSP, [S("rows", agg("count")), S("rows_with_bill_ref", agg("count", psp("bill_ref")))],
    covers="Counts provider rows and those with a bill_ref; bill_ref is empty in every row.")
P["Q216"] = multi(
    plan(PSP, [S("transactions", agg("count")), S("avg_delay_s", op("*", agg("avg", fn2("hours_between", psp("initiated_ts"), psp("status_ts"))), L(3600))),
               S("max_delay_s", op("*", agg("max", fn2("hours_between", psp("initiated_ts"), psp("status_ts"))), L(3600)))],
         where=[eq(psp("status"), L("success")), eq(fn("day", psp("initiated_ts")), L("2026-06-20"))], layer="ontology",
         covers="Confirmation delay (status_ts minus initiated_ts, seconds) for successes on 20 June; average shown, median not computable here."),
    plan(PSP, [S("transactions", agg("count")), S("avg_delay_s", op("*", agg("avg", fn2("hours_between", psp("initiated_ts"), psp("status_ts"))), L(3600))),
               S("max_delay_s", op("*", agg("max", fn2("hours_between", psp("initiated_ts"), psp("status_ts"))), L(3600)))],
         where=[eq(psp("status"), L("success")), ne(fn("day", psp("initiated_ts")), L("2026-06-20")), JUNE_TS(psp("initiated_ts"))], layer="ontology",
         covers="Same delay for successes on all other June days."))
P["Q217"] = plan(ST, [S("mdr_inr", agg("sum", st("mdr_inr"))), S("settlement_days", agg("count"))], where=[btw(st("settlement_date"), *JUNE_D)],
    covers="Sum of mdr_inr over June 2026 settlement rows.")
P["Q218"] = multi(
    plan(RF, [S("refunds", agg("count")), S("avg_hours", agg("avg", fn2("hours_between", rf("requested_ts"), rf("completed_ts")))),
              S("min_hours", agg("min", fn2("hours_between", rf("requested_ts"), rf("completed_ts")))),
              S("max_hours", agg("max", fn2("hours_between", rf("requested_ts"), rf("completed_ts"))))],
         where=[notnull(rf("completed_ts"))], layer="ontology",
         covers="Request-to-completion time of refunds (the request clock, not the extra-debit clock)."),
    plan(RF, [S("refund_id", rf("refund_id")), S("hours", fn2("hours_between", rf("requested_ts"), rf("completed_ts")))],
         where=[notnull(rf("completed_ts"))], order_by=[ob("hours", "asc")], limit=200, layer="ontology",
         covers="Each refund's request-to-completion hours in order, from which the median is read."))
P["Q219"] = multi(
    plan(CC, [S("resolution", cc("resolution")), S("complaints", agg("count")), S("resolved", agg("count", cc("resolved_ts"))),
              S("avg_hours", agg("avg", fn2("hours_between", cc("complaint_ts"), cc("resolved_ts")))),
              S("max_hours", agg("max", fn2("hours_between", cc("complaint_ts"), cc("resolved_ts"))))],
         group_by=[cc("resolution")], layer="ontology",
         covers="Complaints resolved (resolved_ts not null) and resolution time on the complaint clock, by resolution."),
    plan(CC, [S("rrn", cc("rrn")), S("hours", fn2("hours_between", cc("complaint_ts"), cc("resolved_ts")))],
         where=[notnull(cc("resolved_ts"))], order_by=[ob("hours", "asc")], limit=200, layer="ontology",
         covers="Each resolved complaint's hours in order, from which the median is read."))
P["Q220"] = plan(CC, [S("rrn", cc("rrn")), S("bill_id", cc("bill_id")), S("kind", cc("kind")), S("resolution", cc("resolution")), S("complaint_ts", cc("complaint_ts"))],
    joins=[J(RF, [(CC + ".rrn", RF + ".rrn")], "left")], where=[isnull(rf("refund_id"))], order_by=[ob("complaint_ts", "asc")], limit=200, layer="ontology",
    covers="Complaints whose rrn has no row in upi-refunds-june.")
P["Q221"] = multi(
    plan(ST, [S("settlement_date", st("settlement_date")), S("refunds_inr", st("refunds_inr"))], where=[gt(st("refunds_inr"), L(0))],
         order_by=[ob("settlement_date", "asc")], covers="Settlement dates with refunds_inr above zero."),
    plan(ST, [S("refunds_inr_total", agg("sum", st("refunds_inr")))], covers="Sum of refunds_inr over all settlements."),
    plan(RF, [S("refund_amount_total", agg("sum", rf("amount_inr"))), S("refunds", agg("count"))], covers="Sum of amount_inr over all UPI refunds, to compare with the settlement total."))
P["Q222"] = plan(PP, [S("day", fn("day", pp("ts"))), S("tender", pp("tender")), S("takings_inr", agg("sum", pp("amount_inr"))), S("bills", agg("count"))],
    where=[APPROVED, JUNE_TS(pp("ts"))], group_by=[fn("day", pp("ts")), pp("tender")], order_by=[ob("day", "asc")], limit=200,
    covers="Takings by day and tender from approved payments (whole bills); shares are each tender over the day's total. Till lines hold only the eleven followed items, so they are not used.")
P["Q223"] = {"cannot": "At the schema layer one table cannot compare a payment with till lines; and till lines hold only the eleven followed items, so a bill total from them is not the bill's full value."}
P["Q225"] = multi(
    plan(PP, [S("bill_id", pp("bill_id")), S("attempts", agg("count")), S("first_ts", agg("min", pp("ts"))), S("last_ts", agg("max", pp("ts")))],
         where=[JUNE_TS(pp("ts"))], group_by=[pp("bill_id")], having=[ge(agg("count"), L(3))], order_by=[ob("attempts")], limit=200,
         covers="Bills with three or more payment attempts."),
    plan(PP, [S("bill_id", pp("bill_id")), S("attempt", pp("attempt")), S("ts", pp("ts")), S("tender", pp("tender")), S("till_status", pp("till_status"))],
         where=[ne(pp("till_status"), L("approved")), JUNE_TS(pp("ts"))], order_by=[ob("bill_id", "asc"), ob("ts", "asc")], limit=200,
         covers="Failed or declined attempts per bill in order (tender and till_status); with the bills above and each bill's final approved attempt this gives the sequence."),
    plan(PP, [S("attempt", pp("attempt")), S("tender", pp("tender")), S("till_status", pp("till_status")), S("attempts", agg("count"))],
         where=[JUNE_TS(pp("ts"))], group_by=[pp("attempt"), pp("tender"), pp("till_status")], order_by=[ob("attempt", "asc")],
         covers="Tender and till_status at each attempt number across all bills."))
P["Q226"] = multi(
    plan(PSP, [S("provider_status", psp("status")), S("till_status", pp("till_status")), S("transactions", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
         joins=[J(PP, [(PSP + ".rrn", PP + ".rrn")], "left")], group_by=[psp("status"), pp("till_status")], layer="ontology",
         covers="bill_ref is empty, so the reconciliation joins on rrn: provider status against till status for every June UPI transaction."),
    plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count")), S("with_rrn", agg("count", pp("rrn")))], where=[UPI, JUNE_TS(pp("ts"))],
         group_by=[pp("till_status")], covers="Till side of the reconciliation: UPI attempts by till_status and how many carry an rrn."))
P["Q227"] = plan(ST, [S("mdr_inr", agg("sum", st("mdr_inr"))), S("gross_inr", agg("sum", st("gross_inr"))), S("upi_credits", agg("sum", st("upi_credits"))),
                      S("mdr_pct_of_gross", op("*", op("/", agg("sum", st("mdr_inr")), agg("sum", st("gross_inr"))), L(100)))],
    where=[btw(st("settlement_date"), *JUNE_D)], layer="ontology",
    covers="Checks the Rs 8,082 premise: total MDR, gross UPI credited and MDR as a share of gross (the recorded basis of the fee).")
P["Q228"] = multi(
    plan(PP, [S("bill_id", pp("bill_id")), S("ts", pp("ts")), S("amount_inr", pp("amount_inr"))], where=[UPI, TIMEOUT, JUNE_TS(pp("ts"))],
         order_by=[ob("ts", "asc")], limit=200, layer="knowledge",
         covers="Every June UPI timeout with time and amount (no rrn); amount is not a join key, so any 60-second match is a stand-in."),
    plan(PSP, [S("rrn", psp("rrn")), S("initiated_ts", psp("initiated_ts")), S("amount_inr", psp("amount_inr")), S("status", psp("status"))],
         joins=[J(PP, [(PSP + ".rrn", PP + ".rrn")], "left")], where=[isnull(pp("rrn"))], order_by=[ob("initiated_ts", "asc")], limit=200, layer="knowledge",
         covers="Provider transactions with no till rrn, the candidates for the timeouts; equal amounts close in time make a one-to-one match uncertain."))
P["Q229"] = multi(
    plan(CC, [S("kind", cc("kind")), S("provider_status", psp("status")), S("resolution", cc("resolution")), S("complaints", agg("count"))],
         joins=[J(PSP, [(CC + ".rrn", PSP + ".rrn")])], group_by=[cc("kind"), psp("status"), cc("resolution")], layer="ontology",
         covers="Complaints by kind against the provider's final status of the same rrn and how they were resolved."),
    plan(CC, [S("rrn", cc("rrn")), S("bill_id", cc("bill_id")), S("amount_inr", cc("amount_inr")), S("resolution", cc("resolution"))],
         joins=[J(PSP, [(CC + ".rrn", PSP + ".rrn")])], where=[eq(cc("kind"), L("charged twice")), eq(psp("status"), L("returned"))], limit=200, layer="ontology",
         covers="'charged twice' complaints whose rrn the provider marks 'returned'."))
P["Q230"] = multi(
    plan(ST, [S("gross_inr", agg("sum", st("gross_inr"))), S("refunds_inr", agg("sum", st("refunds_inr"))), S("mdr_inr", agg("sum", st("mdr_inr"))),
              S("net_inr", agg("sum", st("net_inr"))), S("upi_credits", agg("sum", st("upi_credits")))],
         where=[btw(st("settlement_date"), *JUNE_D)], covers="Bank side: June UPI settlements in total."),
    plan(PP, [S("approved_upi_payments", agg("count")), S("amount_inr", agg("sum", pp("amount_inr")))], where=[UPI, APPROVED, JUNE_TS(pp("ts"))],
         covers="Till side: approved UPI payments in June; credits and gross above these are money the tills never approved."))
P["Q231"] = multi(
    plan(PSP, [S("status", psp("status")), S("transactions", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))], group_by=[psp("status")], layer="knowledge",
         covers="Provider transactions by status; settlements are daily totals with no rrn, so no rrn can be named as unsettled."),
    plan(PSP, [S("day", fn("day", psp("status_ts"))), S("successes", agg("count")), S("amount_inr", agg("sum", psp("amount_inr")))],
         where=[eq(psp("status"), L("success"))], group_by=[fn("day", psp("status_ts"))], order_by=[ob("day", "asc")], layer="knowledge",
         covers="Provider successes per day, to compare with daily settlement credits (a stand-in for per-rrn settlement)."),
    plan(ST, [S("settlement_date", st("settlement_date")), S("upi_credits", st("upi_credits")), S("gross_inr", st("gross_inr"))],
         order_by=[ob("settlement_date", "asc")], layer="knowledge", covers="Daily settlement credits and gross."))
P["Q232"] = plan(PP, [S("till_status", pp("till_status")), S("attempts", agg("count"))], where=[UPI, eq(fn("day", pp("ts")), L("2026-06-20"))],
    group_by=[pp("till_status")], layer="knowledge",
    covers="UPI attempts on 20 June by till_status; the payment app (Google Pay, PhonePe, Paytm) is not recorded, so no per-app rate exists.")
P["Q233"] = extra_debit_plan(
    select=[S("extra_debits", agg("count")), S("bills_linked", agg("count_distinct", pp("bill_id")))], layer="knowledge",
    covers="Checks the 24 double-charged count; no phone number or UPI VPA is recorded (no customer identity), only rrn and bill.")
P["Q234"] = plan(PL, [S("unit_price", pl("unit_price")), S("lines", agg("count")), S("units", agg("sum", pl("qty"))),
                      S("first_day", agg("min", fn("day", pl("bill_ts")))), S("last_day", agg("max", fn("day", pl("bill_ts"))))],
    where=[eq(pl("sku_scanned"), L("ATTA-WW-5KG"))], group_by=[pl("unit_price")], layer="knowledge",
    covers="Prices 5 kg atta sold at (May-June) and units at each; demand is not recorded, so elasticity can only be read from sales at different prices, if any.")
P["Q235"] = plan(PL, [S("sku", pl("sku_scanned")), S("unit_price", pl("unit_price")), S("units", agg("sum", pl("qty"))), S("lines", agg("count"))],
    where=[JUNE_TS(pl("bill_ts"))], group_by=[pl("sku_scanned"), pl("unit_price")], order_by=[ob("sku", "asc")], limit=200, layer="knowledge",
    covers="Prices charged per followed item in June; promotions are not recorded, so only price variations are visible.")
P["Q236"] = multi(
    plan(PP, [S("takings_inr", agg("sum", pp("amount_inr"))), S("bills", agg("count"))], where=[APPROVED, JUNE_TS(pp("ts"))], layer="knowledge",
         covers="June takings from approved payments; costs beyond one per product (rent, staff, utilities) are not recorded."),
    plan(DS, [S("sku", ds("sku")), S("revenue_inr", agg("sum", ds("revenue_inr"))), S("cost_at_list_inr", COSTX),
              S("list_margin_inr", op("-", agg("sum", ds("revenue_inr")), COSTX))],
         joins=[J(PR, [(DS + ".sku", PR + ".sku")])], where=[btw(ds("date"), *JUNE_D)], group_by=[ds("sku")], layer="knowledge",
         covers="List margin (stand-in) per followed item (the eleven only; add the rows for the total): revenue minus units times the single cost; not profit."))
def list_margin_plan(sku, covers):
    return plan(DS, [S("units_sold", agg("sum", ds("units_sold"))), S("revenue_inr", agg("sum", ds("revenue_inr"))),
                     S("cost_inr_per_unit", agg("max", pr("cost_inr"))), S("cost_at_list_inr", COSTX),
                     S("list_margin_inr", op("-", agg("sum", ds("revenue_inr")), COSTX)),
                     S("list_margin_pct", op("*", op("/", op("-", agg("sum", ds("revenue_inr")), COSTX), agg("sum", ds("revenue_inr"))), L(100)))],
                joins=[J(PR, [(DS + ".sku", PR + ".sku")])], where=[eq(ds("sku"), L(sku)), btw(ds("date"), *JUNE_D)], layer="knowledge", covers=covers)
P["Q237"] = list_margin_plan("ATTA-WW-5KG", "List margin (stand-in) on 5 kg atta in June: revenue minus units times the single recorded cost; real purchase costs, rebates and freight are not recorded.")
P["Q238"] = plan(DS, [S("sku", ds("sku")), S("revenue_inr", agg("sum", ds("revenue_inr"))),
                      S("list_margin_inr", op("-", agg("sum", ds("revenue_inr")), COSTX))],
    joins=[J(PR, [(DS + ".sku", PR + ".sku")])], where=[btw(ds("date"), *JUNE_D)], group_by=[ds("sku")], order_by=[ob("list_margin_inr")], layer="knowledge",
    covers="June revenue and list margin per followed item; shelf space (square feet) is not recorded, so per-square-foot earnings cannot be computed.")
P["Q239"] = multi(
    plan("shelf-audits-june", [S("sku", c("shelf-audits-june.sku")), S("status", c("shelf-audits-june.status")), S("audits", agg("count"))],
         group_by=[c("shelf-audits-june.sku"), c("shelf-audits-june.status")], order_by=[ob("sku", "asc")], layer="knowledge",
         covers="Shelf-audit snapshots by item and status: the empty shelves a camera would watch; audits are 11:00 snapshots, not hours off shelf."),
    plan(DS, [S("sku", ds("sku")), S("avg_daily_revenue_inr", agg("avg", ds("revenue_inr"))), S("avg_daily_units", agg("avg", ds("units_sold")))],
         group_by=[ds("sku")], layer="knowledge",
         covers="Average daily sales per item, to value an empty day; camera cost and lost sales are not recorded."))
P["Q240"] = plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("pack", pr("pack")), S("price_inr", pr("price_inr"))], where=[eq(pr("sku"), L("ATTA-WW-5KG"))],
    covers="Selling price of ATTA-WW-5KG from products.")
P["Q242"] = multi(
    plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("cost_inr", pr("cost_inr"))], where=[eq(pr("sku"), L("RICE-SM-5KG"))], layer="knowledge",
         covers="The single recorded cost for rice; a dated wholesale purchase price is not recorded."),
    plan("goods-receipts-june", [S("lines", agg("count")), S("units_booked", agg("sum", c("goods-receipts-june.units_booked")))],
         where=[eq(c("goods-receipts-june.sku_booked"), L("RICE-SM-5KG")), eq(fn("day", c("goods-receipts-june.received_ts")), L("2026-06-12"))], layer="knowledge",
         covers="Rice received on 12 June; receipts carry no price."))
P["Q243"] = plan(PR, [S("products_over_100", agg("count"))], where=[gt(pr("price_inr"), L(100))], covers="Products with price_inr above 100.")
P["Q244"] = list_margin_plan("RICE-SM-5KG", "List margin (stand-in) on rice in June: revenue minus units times the single recorded cost; not profit, other costs not recorded.")
P["Q245"] = plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("cost_inr", pr("cost_inr"))], where=[eq(pr("sku"), L("SUGAR-1KG"))], covers="Recorded cost of SUGAR-1KG.")
P["Q246"] = plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("price_inr", pr("price_inr")), S("cost_inr", pr("cost_inr")),
                      S("list_margin_pct", op("*", op("/", op("-", pr("price_inr"), pr("cost_inr")), pr("price_inr")), L(100)))],
    order_by=[ob("list_margin_pct")], layer="knowledge",
    covers="List margin % per product from the single cost per product (a stand-in, not a real margin).")
P["Q247"] = multi(
    plan(PL, [S("lines_not_qty_x_price", agg("count"))], where=[ne(pl("line_amount"), op("*", pl("qty"), pl("unit_price"))), JUNE_TS(pl("bill_ts"))], layer="ontology",
         covers="Checks the premise: June till lines where line_amount differs from qty times unit_price."),
    plan(PL, [S("sku", pl("sku_scanned")), S("lines_off_list_price", agg("count")), S("min_unit_price", agg("min", pl("unit_price"))),
              S("list_price_inr", agg("max", pr("price_inr")))],
         joins=[J(PR, [(PL + ".sku_scanned", PR + ".sku")])], where=[ne(pl("unit_price"), pr("price_inr")), JUNE_TS(pl("bill_ts"))],
         group_by=[pl("sku_scanned")], layer="ontology",
         covers="June till lines sold at a unit price different from the list price, per item; line_amount = qty x unit_price alone cannot show a discount."))
P["Q248"] = plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("pack", pr("pack")), S("gtin", pr("gtin"))], where=[eq(pr("sku"), L("ATTA-WW-5KG"))], layer="knowledge",
    covers="What is recorded for 5 kg atta; brand and manufacturer are not recorded.")
P["Q249"] = multi(
    plan(PL, [S("lines_below_list", agg("count")), S("units", agg("sum", pl("qty")))],
         joins=[J(PR, [(PL + ".sku_scanned", PR + ".sku")])],
         where=[eq(pl("sku_scanned"), L("BREAD-WHITE-400G")), lt(pl("unit_price"), pr("price_inr")), JUNE_TS(pl("bill_ts"))], layer="knowledge",
         covers="Bread sold below list price in June; markdowns and their link to expiry are not recorded."),
    plan("write-offs-june", [S("reason", c("write-offs-june.reason")), S("units", agg("sum", c("write-offs-june.units")))],
         where=[eq(c("write-offs-june.sku"), L("BREAD-WHITE-400G")), btw(c("write-offs-june.date"), *JUNE_D)], group_by=[c("write-offs-june.reason")], layer="knowledge",
         covers="Bread written off in June by reason."))
P["Q251"] = plan(PP, [S("hour", fn("hour", pp("ts"))), S("bills", agg("count")), S("days", agg("count_distinct", fn("day", pp("ts"))))],
    where=[APPROVED], group_by=[fn("hour", pp("ts"))], order_by=[ob("hour", "asc")], layer="knowledge",
    covers="Bills per hour of day in June (bills as the stand-in for shoppers); staffing standards and staff are not recorded.")
P["Q252"] = plan("fresh-deliveries-june", [S("delivery_ts", c("fresh-deliveries-june.delivery_ts")), S("sku", c("fresh-deliveries-june.sku")), S("units", c("fresh-deliveries-june.units"))],
    where=[eq(c("fresh-deliveries-june.route"), L("R-07")), eq(fn("day", c("fresh-deliveries-june.delivery_ts")), L("2026-06-10"))], layer="knowledge",
    covers="R-07 deliveries on 10 June; the driver is not recorded.")
P["Q253"] = {"cannot": "No table identifies a cashier or till operator; payments record only bill, tender, status and time."}
P["Q255"] = plan("fresh-deliveries-june", [S("deliveries", agg("count")), S("units", agg("sum", c("fresh-deliveries-june.units"))),
                                           S("first", agg("min", c("fresh-deliveries-june.delivery_ts"))), S("last", agg("max", c("fresh-deliveries-june.delivery_ts")))],
    where=[eq(c("fresh-deliveries-june.route"), L("R-12")), eq(c("fresh-deliveries-june.sku"), L("CURD-500G")), JUNE_TS(c("fresh-deliveries-june.delivery_ts"))], layer="knowledge",
    covers="Curd deliveries on route R-12 in June; the supplier is not recorded.")
P["Q256"] = plan("stock-counts-june", [S("sku", c("stock-counts-june.sku")), S("count_ts", c("stock-counts-june.count_ts")), S("book_before", c("stock-counts-june.book_before")),
                                      S("counted", c("stock-counts-june.counted")), S("adjustment", c("stock-counts-june.adjustment"))],
    where=[eq(c("stock-counts-june.trigger"), L("manager request after complaints"))], order_by=[ob("count_ts", "asc")], layer="knowledge",
    covers="Counts triggered by a manager request after complaints; which manager is not recorded.")
DP = "dc-pick-confirmations-june"
P["Q257"] = multi(
    plan(DP, [S("pick_ts", c(DP + ".pick_ts")), S("order_id", c(DP + ".order_id")), S("sku", c(DP + ".sku")), S("cases_ordered", c(DP + ".cases_ordered")),
              S("cases_confirmed", c(DP + ".cases_confirmed")), S("confirmed_by", c(DP + ".confirmed_by"))],
         where=[eq(c(DP + ".slot"), L("A-07-03")), eq(fn("day", c(DP + ".pick_ts")), L("2026-06-22"))], order_by=[ob("pick_ts", "asc")], layer="knowledge",
         covers="Picks from slot A-07-03 on 22 June; confirmations record the slot label scan, not the picker."),
    plan("dc-stock-adjustments-june", [S("adjusted_ts", c("dc-stock-adjustments-june.adjusted_ts")), S("sku", c("dc-stock-adjustments-june.sku")),
                                       S("cases", c("dc-stock-adjustments-june.cases")), S("reason", c("dc-stock-adjustments-june.reason"))],
         where=[eq(c("dc-stock-adjustments-june.slot"), L("A-07-03"))], layer="knowledge",
         covers="Warehouse adjustments at slot A-07-03; no person is recorded."))
P["Q258"] = plan("shelf-audits-june", [S("sku", c("shelf-audits-june.sku")), S("empty_audits", agg("count"))],
    where=[eq(c("shelf-audits-june.status"), L("empty")), JUNE_TS(c("shelf-audits-june.audit_ts"))], group_by=[c("shelf-audits-june.sku")], order_by=[ob("empty_audits")], layer="knowledge",
    covers="Empty-shelf audits in June, the only recorded sign of shoppers not finding items; shoppers who went elsewhere and their reasons are not recorded.")
P["Q259"] = {"cannot": "Nothing is recorded about other stores or the area's total sales, so no market share can be formed."}
def daily_takings(lo, hi, covers):
    return plan(PP, [S("day", fn("day", pp("ts"))), S("bills", agg("count")), S("takings_inr", agg("sum", pp("amount_inr")))],
                where=[APPROVED, btw(fn("day", pp("ts")), lo, hi)], group_by=[fn("day", pp("ts"))], order_by=[ob("day", "asc")], layer="knowledge", covers=covers)
P["Q260"] = daily_takings(*JUNE_D, "Daily bills and takings in June; weather, festivals and local events are not recorded, so only the daily pattern can be shown.")
P["Q261"] = {"cannot": "Records cover Store 014 only; nothing about the chain's other stores is recorded."}
P["Q262"] = {"cannot": "Food-safety and labelling rules, inspections and compliance are not recorded."}
P["Q263"] = {"cannot": "No competitor prices are recorded."}
P["Q264"] = daily_takings("2026-06-07", "2026-06-21", "Daily bills and takings around 14 June; a road closure and lost sales are not recorded, so only a dip against nearby days can be shown.")
P["Q265"] = daily_takings(*JUNE_D, "Daily bills and takings in June to check for a spike; festivals are not recorded.")
P["Q266"] = multi(
    plan(PP, [S("day", fn("day", pp("ts"))), S("till_status", pp("till_status")), S("attempts", agg("count"))],
         where=[UPI, isin(pp("till_status"), ["failed", "failed: no response"]), JUNE_TS(pp("ts"))], group_by=[fn("day", pp("ts")), pp("till_status")],
         order_by=[ob("day", "asc")], layer="knowledge",
         covers="UPI technical failures per day as a trace of connectivity trouble; outages are not recorded."),
    daily_takings(*JUNE_D, "Bills per day; a day with no or few bills may show a disruption, but outages are not recorded."))
P["Q267"] = plan(PR, [S("products", agg("count"))], covers="Rows in products.")
P["Q268"] = multi(
    plan("goods-receipts-june", [S("lines", agg("count"))], where=[ne(c("goods-receipts-june.asn_sku"), c("goods-receipts-june.sku_booked"))], layer="ontology",
         covers="Receipt lines where the booked sku disagrees with the shipping notice sku (receipt copies vs observes)."),
    plan(PL, [S("lines", agg("count"))], joins=[J(PR, [(PL + ".gtin_scanned", PR + ".gtin")])], where=[ne(pl("sku_scanned"), pr("sku"))], layer="ontology",
         covers="Till lines whose scanned GTIN belongs to a different product than the sku booked."),
    plan(DP, [S("lines", agg("count"))], joins=[J("shipping-notice-lines-june", [(DP + ".order_id", "shipping-notice-lines-june.order_id"), (DP + ".sku", "shipping-notice-lines-june.sku")])],
         where=[ne(c(DP + ".cases_confirmed"), c("shipping-notice-lines-june.cases"))], layer="ontology",
         covers="Pick lines whose confirmed cases disagree with the notice line for the same order and sku (full key)."),
    plan(PSP, [S("transactions", agg("count"))], joins=[J(PP, [(PSP + ".rrn", PP + ".rrn")], "left")],
         where=[eq(psp("status"), L("success")), OR(isnull(pp("till_status")), ne(pp("till_status"), L("approved")))], layer="ontology",
         covers="Provider successes the till does not show as approved. Only four of the joins are checked; the '12 joins' list is not defined in the records."))
P["Q269"] = multi(
    plan(PP, [S("days_with_bills", agg("count_distinct", fn("day", pp("ts")))), S("first_day", agg("min", fn("day", pp("ts")))), S("last_day", agg("max", fn("day", pp("ts"))))],
         where=[APPROVED, JUNE_TS(pp("ts"))], layer="knowledge",
         covers="Days in June with approved payments; sales records end on 28 June, so 29-30 June trading is not recorded."),
    plan(ST, [S("settlement_days", agg("count")), S("last_settlement", agg("max", st("settlement_date")))], where=[btw(st("settlement_date"), *JUNE_D)], layer="knowledge",
         covers="Settlement days in June (credits for earlier trading)."))
def sales_sum(skus, covers, lo="2026-06-01", hi="2026-06-30", by_sku=False):
    w = [isin(ds("sku"), skus) if len(skus) > 1 else eq(ds("sku"), L(skus[0])), btw(ds("date"), lo, hi)]
    sel = [S("units_sold", agg("sum", ds("units_sold")))]
    if by_sku:
        return plan(DS, [S("sku", ds("sku"))] + sel, where=w, group_by=[ds("sku")], covers=covers)
    return plan(DS, sel, where=w, covers=covers)
P["Q271"] = multi(sales_sum(ATTA, "Units of all three atta packs (1, 5, 10 kg) sold in June."),
                  sales_sum(ATTA, "Units per atta pack in June.", by_sku=True))
P["Q272"] = plan("write-offs-june", [S("write_offs", agg("count")), S("units", agg("sum", c("write-offs-june.units")))], covers="All write-off rows (June) and units written off.")
P["Q274"] = multi(
    plan(PR, [S("sku", pr("sku")), S("name", pr("name")), S("pack", pr("pack"))], where=[isin(pr("sku"), ["MILK-TONED-500ML", "MILK-FC-500ML"])],
         covers="Milk packs sold: only 500 ml pouches exist; no 1-litre toned milk."),
    sales_sum(["MILK-TONED-500ML"], "Units of toned milk 500 ml pouches sold in June (the nearest product)."))
def kg_plan(sku, kg):
    return plan(DS, [S("pack", pr("pack")), S("units_sold", agg("sum", ds("units_sold"))), S("kg", op("*", agg("sum", ds("units_sold")), L(kg)))],
                joins=[J(PR, [(DS + ".sku", PR + ".sku")])], where=[eq(ds("sku"), L(sku)), btw(ds("date"), *JUNE_D)], group_by=[pr("pack")], layer="ontology",
                covers="Weight definition: units of %s sold in June times its pack size %s kg (from products.pack)." % (sku, kg))
P["Q275"] = multi(kg_plan("ATTA-WW-1KG", 1), kg_plan("ATTA-WW-5KG", 5), kg_plan("ATTA-WW-10KG", 10))
P["Q276"] = plan(ST, [S("days_over_4_lakh", agg("count"))], where=[gt(st("net_inr"), L(400000)), btw(st("settlement_date"), *JUNE_D)],
    covers="June settlement days with net_inr above Rs 4,00,000.")
P["Q277"] = plan(PL, [S("day", fn("day", pl("bill_ts"))), S("units", agg("sum", pl("qty")))],
    where=[eq(pl("sku_scanned"), L("ATTA-WW-5KG")), isin(fn("day", pl("bill_ts")), ["2026-05-06", "2026-06-05"])], group_by=[fn("day", pl("bill_ts"))],
    covers="06/05/2026 read both ways (6 May and 5 June): 5 kg atta units on the till lines for each date.")
P["Q278"] = multi(
    sales_sum(["ATTA-WW-5KG"], "5 kg atta units sold on 11 June 2026 (a Thursday, not a Friday).", "2026-06-11", "2026-06-11"),
    sales_sum(["ATTA-WW-5KG"], "5 kg atta units on Friday 12 June, in case Friday was meant.", "2026-06-12", "2026-06-12"))
P["Q279"] = plan("shipments-june", [S("shipment_id", c("shipments-june.shipment_id")), S("pallets", c("shipments-june.pallets"))],
    where=[eq(c("shipments-june.shipment_id"), L("SHP-260612"))], covers="Pallets on shipment SHP-260612.")
P["Q280"] = multi(
    plan("shelf-audits-june", [S("audit_ts", c("shelf-audits-june.audit_ts")), S("status", c("shelf-audits-june.status"))],
         where=[eq(c("shelf-audits-june.sku"), L("ATTA-WW-5KG")), JUNE_TS(c("shelf-audits-june.audit_ts"))], order_by=[ob("audit_ts", "asc")], layer="knowledge",
         covers="11:00 shelf audits of 5 kg atta in June: when the shelf was seen empty (snapshots, not hours)."),
    plan(DS, [S("date", ds("date")), S("units_sold", ds("units_sold"))], where=[eq(ds("sku"), L("ATTA-WW-5KG")), btw(ds("date"), *JUNE_D)],
         order_by=[ob("date", "asc")], layer="knowledge",
         covers="Daily 5 kg atta sales; the ballpark of lost sales is the shortfall on empty-shelf days against normal days. Walk-outs are not recorded; this is an estimate, and bills stand in for shoppers."))
P["Q281"] = multi(
    extra_debit_plan(refunds=True, select=[S("extra_debits", agg("count")), S("refunded", agg("count", rf("refund_id"))), S("amount_inr", agg("sum", psp("amount_inr")))],
         layer="knowledge", covers="Checks the 26: provider successes with no approved till payment and how many already have a refund. Refunds cannot be issued from the records."),
    extra_debit_plan(extra_where=[isnull(rf("refund_id"))], refunds=True,
         select=[S("rrn", psp("rrn")), S("amount_inr", psp("amount_inr")), S("debited_ts", psp("status_ts"))], order_by=[ob("debited_ts", "asc")], limit=200,
         layer="knowledge", covers="The extra debits still without a refund, by RRN, for the store to act on."))
P["Q282"] = sales_sum(["ATTA-WW-5KG"], "Units (bags) of 5 kg atta sold in June 2026.")
P["Q283"] = plan(RF, [S("refunds", agg("count")), S("amount_inr", agg("sum", rf("amount_inr")))], where=[JUNE_TS(rf("requested_ts"))],
    covers="UPI refunds requested in June 2026 (upi-refunds-june) and their amount.")
P["Q284"] = sales_sum(["SUGAR-1KG"], "Units (1 kg packets) of sugar sold in June 2026.")
P["Q285"] = plan(PP, [S("upi_timeouts", agg("count")), S("timeouts_with_rrn", agg("count", pp("rrn")))], where=[UPI, TIMEOUT, JUNE_TS(pp("ts"))],
    covers="June UPI attempts with till_status 'failed: no response', and how many carry an rrn.")
P["Q286"] = multi(
    plan(DS, [S("date", ds("date")), S("units_sold", ds("units_sold"))], where=[eq(ds("sku"), L("ATTA-WW-5KG")), btw(ds("date"), *JUNE_D)], order_by=[ob("date", "asc")],
         covers="Daily 5 kg atta sales, to check the week-2 (8-14 June) drop."),
    plan("inventory-book-june", [S("date", c("inventory-book-june.date")), S("book_on_hand_close", c("inventory-book-june.book_on_hand_close"))],
         where=[eq(c("inventory-book-june.sku"), L("ATTA-WW-5KG")), btw(c("inventory-book-june.date"), *JUNE_D)], order_by=[ob("date", "asc")],
         covers="Book stock of 5 kg atta per day (a belief, not the shelf)."),
    plan("shelf-audits-june", [S("audit_ts", c("shelf-audits-june.audit_ts")), S("status", c("shelf-audits-june.status"))],
         where=[eq(c("shelf-audits-june.sku"), L("ATTA-WW-5KG")), JUNE_TS(c("shelf-audits-june.audit_ts"))], order_by=[ob("audit_ts", "asc")],
         covers="Shelf audits of 5 kg atta: whether the shelf was empty while the books showed stock; shelf space is not recorded."))
P["Q287"] = timeout_plans()
P["Q288"] = multi(
    plan(PP, [S("approved_payments", agg("count")), S("bills", agg("count_distinct", pp("bill_id")))], where=[APPROVED, JUNE_TS(pp("ts"))],
         covers="Checks the premise: approved payments and distinct bills in June."),
    extra_debit_plan(select=[S("extra_debits", agg("count")), S("bills_linked", agg("count_distinct", pp("bill_id"))), S("amount_inr", agg("sum", psp("amount_inr")))],
         covers="Extra debit definition: provider successes with no approved till payment; one approved payment per bill does not rule out a double charge."))
P["Q290"] = multi(
    plan(PP, [S("takings_inr", agg("sum", pp("amount_inr"))), S("bills", agg("count"))], where=[APPROVED, JUNE_TS(pp("ts"))], layer="knowledge",
         covers="June takings; rent, staff salaries and other costs are not recorded, so net profit cannot be computed."),
    plan(DS, [S("sku", ds("sku")), S("revenue_inr", agg("sum", ds("revenue_inr"))),
              S("list_margin_inr", op("-", agg("sum", ds("revenue_inr")), COSTX))],
         joins=[J(PR, [(DS + ".sku", PR + ".sku")])], where=[btw(ds("date"), *JUNE_D)], group_by=[ds("sku")], layer="knowledge",
         covers="List margin (stand-in) per followed item (eleven only; add rows for the total); not profit."))
P["Q291"] = sales_sum(["ATTA-WW-5KG"], "Bags of 5 kg atta sold in June 2026.")

json.dump(P, open("/tmp/moe/s2/plans-opus-b3.json", "w"), indent=1)
print(len(P), sum(1 for v in P.values() if "cannot" in v))
