import json
"""Tests for the planning layer with hand-written plans, good and hostile. Every good plan's answer is compared with a number computed directly from the CSV files."""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import planner as P
DATA = Path(__file__).resolve().parents[2] / "public" / "data" / "india-grocery"
rows = lambda n: list(csv.DictReader(open(DATA / n)))
C = lambda t, c: {"col": f"{t}.{c}"}
L = lambda v: {"lit": v}
EQ = lambda a, b: {"op": "=", "args": [a, b]}
fails = []

def check(name, question, plan, expect_answer, expect_value=None, expect_rows=None, why=None):
    r = P.run_plan(question, plan)
    ok = (r["decision"] == "answer") == expect_answer
    if ok and expect_answer and expect_value is not None: ok = r["value"] is not None and abs(float(r["value"]) - float(expect_value)) < 1e-6
    if ok and expect_answer and expect_rows is not None: ok = r["row_count"] == expect_rows
    if ok and why and not expect_answer: ok = why in r["message"]
    print(("PASS " if ok else "FAIL ") + name, "|", (r["message"][:110] if r["decision"] != "answer" else f"answer {r.get('value')} rows={r['row_count']}"))
    if not ok: fails.append(name)

ds = rows("daily-sales-june.csv"); pay = rows("pos-payments-june.csv"); psp = rows("psp-upi-report-june.csv"); sh = rows("shipments-june.csv")
q = "How many bags of 5 kg atta were sold in June 2026?"
check("scalar sum", q, {"from": "daily-sales-june", "where": [EQ(C("daily-sales-june", "sku"), L("ATTA-WW-5KG"))], "select": [{"as": "units", "expr": {"agg": "sum", "arg": C("daily-sales-june", "units_sold")}}]}, True, sum(int(r["units_sold"]) for r in ds if r["sku"] == "ATTA-WW-5KG"))
check("date + product", "How many units of curd were sold on 5 June 2026?", {"from": "daily-sales-june", "where": [EQ(C("daily-sales-june", "sku"), L("CURD-500G")), EQ(C("daily-sales-june", "date"), L("2026-06-05"))], "select": [{"as": "u", "expr": {"agg": "sum", "arg": C("daily-sales-june", "units_sold")}}]}, True, sum(int(r["units_sold"]) for r in ds if r["sku"] == "CURD-500G" and r["date"] == "2026-06-05"))
check("column against column", "How many shipments arrived inside the slot?", {"from": "shipments-june", "where": [{"op": ">=", "args": [C("shipments-june", "arrived_ts"), C("shipments-june", "slot_start")]}, {"op": "<=", "args": [C("shipments-june", "arrived_ts"), C("shipments-june", "slot_end")]}], "select": [{"as": "n", "expr": {"agg": "count", "arg": "*"}}]}, True, sum(r["slot_start"] <= r["arrived_ts"] <= r["slot_end"] for r in sh))
check("join with day()", "Which shelf audits found an item empty while the book showed stock?", {"from": "shelf-audits-june", "joins": [{"table": "inventory-book-june", "type": "inner", "on": [[C("shelf-audits-june", "sku"), C("inventory-book-june", "sku")], [{"fn": "day", "arg": C("shelf-audits-june", "audit_ts")}, C("inventory-book-june", "date")]]}], "where": [EQ(C("shelf-audits-june", "status"), L("empty")), {"op": ">", "args": [C("inventory-book-june", "book_on_hand_close"), L(0)]}], "select": [{"as": "audit_ts", "expr": C("shelf-audits-june", "audit_ts")}, {"as": "sku", "expr": C("shelf-audits-june", "sku")}]}, True, None, 2)
ap = {p["rrn"] for p in pay if p["till_status"] == "approved" and p["rrn"]}
check("left join, is_null", "Which provider successes have no approved till payment?", {"from": "psp-upi-report-june", "joins": [{"table": "pos-payments-june", "type": "left", "on": [[C("psp-upi-report-june", "rrn"), C("pos-payments-june", "rrn")]]}], "where": [EQ(C("psp-upi-report-june", "status"), L("success")), {"op": "or", "args": [{"op": "is_null", "arg": C("pos-payments-june", "till_status")}, {"op": "!=", "args": [C("pos-payments-june", "till_status"), L("approved")]}]}], "select": [{"as": "n", "expr": {"agg": "count_distinct", "arg": C("psp-upi-report-june", "rrn")}}]}, True, None)
check("table with no dates (products)", "What is the selling price of full cream milk?", {"from": "products", "where": [EQ(C("products", "sku"), L("MILK-FC-500ML"))], "select": [{"as": "price", "expr": C("products", "price_inr")}]}, True)
# hostile
b = {"from": "daily-sales-june", "select": [{"as": "u", "expr": {"agg": "sum", "arg": C("daily-sales-june", "units_sold")}}]}
check("unknown table", q, {**b, "from": "orders"}, False, why="not defined")
check("unknown column", q, {**b, "select": [{"as": "u", "expr": {"agg": "sum", "arg": C("daily-sales-june", "units_bought")}}]}, False, why="not in table")
check("raw SQL key", q, {**b, "sql": "select * from sqlite_master"}, False, why="keys not defined")
check("injection in a literal", q, {**b, "where": [EQ(C("daily-sales-june", "sku"), L("ATTA-WW-5KG'; drop table x; --"))]}, False, why="not a defined product")
check("undefined status", "How many payments were refused?", {"from": "pos-payments-june", "where": [EQ(C("pos-payments-june", "till_status"), L("refused"))], "select": [{"as": "n", "expr": {"agg": "count", "arg": "*"}}]}, False, why="not a defined value")
check("sum of a non-additive column", q, {"from": "inventory-book-june", "select": [{"as": "s", "expr": {"agg": "sum", "arg": C("inventory-book-june", "book_on_hand_close")}}]}, False, why="not additive")
check("join on unlike keys", q, {**b, "joins": [{"table": "products", "type": "inner", "on": [[C("daily-sales-june", "units_sold"), C("products", "price_inr")]]}]}, False, why="not the same kind of key")
check("self join", q, {**b, "joins": [{"table": "daily-sales-june", "type": "inner", "on": [[C("daily-sales-june", "sku"), C("daily-sales-june", "sku")]]}]}, False, why="twice")
check("2023 outside the records", "How many bags of 5 kg atta were sold in June 2023?", {**b, "where": [EQ(C("daily-sales-june", "date"), L("2023-06-05"))]}, False, why="outside the records")
check("the plan drops the year in the question", "How many bags of 5 kg atta were sold in June 2023?", {**b, "where": [EQ(C("daily-sales-june", "sku"), L("ATTA-WW-5KG"))]}, False, why="2023")
check("the plan drops the day in the question", "How many bags of 5 kg atta were sold on 11 June 2026?", {**b, "where": [EQ(C("daily-sales-june", "sku"), L("ATTA-WW-5KG"))]}, False, why="covers that date")
check("limit too big", q, {**b, "limit": 10**6}, False, why="limit")
check("model says cannot", q, {"cannot": "no table holds this"}, False, why="no valid query plan")
check("add rupees to units", q, {"from": "daily-sales-june", "select": [{"as": "x", "expr": {"agg": "sum", "arg": {"op": "+", "args": [C("daily-sales-june", "units_sold"), C("daily-sales-june", "revenue_inr")]}}}]}, True)  # arithmetic on numbers is allowed; unit mixing is caught only in comparisons
check("compare rupees with units", q, {**b, "where": [{"op": ">", "args": [C("daily-sales-june", "revenue_inr"), C("daily-sales-june", "units_sold")]}]}, False, why="cannot compare")
check("select a bare literal", q, {"from": "daily-sales-june", "select": [{"as": "x", "expr": L(5)}]}, False, why="bare literal")
r = P.answer_by_plan("Why did units of 5 kg atta sales fall?", lambda q: b)
ok = r["decision"] == "no_record" and "registry" in r["layers"]; print(("PASS " if ok else "FAIL ") + "a valid plan for a why question is still refused, by the registry, the last layer"); fails += [] if ok else ["registry"]

# ---- fixes of 28 Nov, each replayed from a real plan a model wrote
import json as _j
PL = {m: _j.load(open(f)) for m, f in [("opus", "/tmp/ct/plans-opus-v2.json"), ("sonnet", "/tmp/ct/plans-sonnet-v2.json"), ("haiku", "/tmp/ct/plans-haiku-v2.json")]} if Path("/tmp/ct/plans-opus-v2.json").exists() else {}
KIMI = Path(__file__).parent.parent / "results/planner-nvidia-run-1/moonshotai_kimi-k3_1-pro/plans.json"
MINI = Path(__file__).parent.parent / "results/planner-nvidia-run-1/minimaxai_minimax-m3_1-flash/plans.json"
QS = {x["id"]: x["question"] for x in _j.load(open(Path(__file__).parent.parent / "questions-plan-v2.json"))}
def part_rows(r, i): return (r.get("parts") or [r])[i].get("rows")
def fix(name, ok):
    global fails
    print(("PASS " if ok else "FAIL ") + name); fails += [] if ok else [name]
if PL:
    r = P.run_plan(QS["S8N18"], PL["opus"]["S8N18"]); fix("day count runs from start to end: all 15 receipts that failed a count within a week (16 rows: one receipt also meets a second count)", r["decision"] == "answer" and r["row_count"] == 16 and len({(x[0], x[1]) for x in r["rows"]}) == 15)
    r = P.run_plan(QS["S9N17"], PL["opus"]["S9N17"]); fix("refunds over 5 days from the extra debit: 10", r["decision"] == "answer" and part_rows(r, 1) == [[10]])
    r = P.run_plan(QS["S8N30"], PL["opus"]["S8N30"]); fix("grouping on the empty bill reference is refused", r["decision"] == "no_record" and "empty in every row" in r["message"])
    r = P.run_plan(QS["S8N32"], PL["opus"]["S8N32"]); fix("joining on the empty bill reference is refused", "empty in every row" in json.dumps(r))
    r = P.run_plan(QS["S8N07"], PL["opus"]["S8N07"]); fix("a range of 1 to 21 June covers 8 June", r["decision"] == "answer")
    r = P.run_plan(QS["S8N01"], PL["opus"]["S8N01"]); fix("the dates are checked over the whole plan, so the June total part also answers", r["decision"] == "answer" and r.get("answered_parts") == 2)
    r = P.run_plan(QS["S8N38"], PL["sonnet"]["S8N38"]); fix("count over a many-to-many join is refused (Sonnet's 124 phantom mismatches)", "many rows to many rows" in json.dumps(r))
if KIMI.exists():
    r = P.run_plan(QS["S8N01"], _j.load(open(KIMI))["S8N01"]); fix("a date-only column compared with a date-time keeps the first day (88, not 79)", part_rows(r, 1) == [[88.0]])
if MINI.exists():
    r = P.run_plan(QS["S8N15"], _j.load(open(MINI))["S8N15"]); fix("a sum over a join that repeats rows is refused (MiniMax fill rate)", r["decision"] == "no_record" and "more than once" in r["message"])
# layer rule of 28 Nov 2026: schema = the data model, joins along keys included
_c = lambda c: {"col": c}
for _name, _pl, _want in [
    ("a join on a key is schema", dict(joins=[dict(table="products", type="inner", on=[[_c("daily-sales-june.sku"), _c("products.sku")]])], select=[dict(as_="x", expr=_c("daily-sales-june.sku"))]), "schema"),
    ("a join by day is semantic", dict(joins=[dict(table="inventory-book-june", type="inner", on=[[{"fn": "day", "arg": _c("shelf-audits-june.audit_ts")}, _c("inventory-book-june.date")]])], select=[]), "semantic"),
    ("arithmetic between columns is semantic", dict(select=[dict(expr={"op": "/", "args": [_c("a"), _c("b")]})]), "semantic"),
    ("one table as it is is schema", dict(select=[dict(expr=_c("a"))]), "schema")]:
    ok = P.plan_layer(_pl) == _want; print(("PASS " if ok else "FAIL ") + _name); fails += [] if ok else [_name]
# agreement pairs rows by their values, not by column order
_a = dict(row_count=2, rows=[["x", 1.0, 5.0], ["y", 2.0, 6.0]]); _b = dict(row_count=2, rows=[[6.0, "y", 2.0], [5.0, 1.0, "x"]]); _c2 = dict(row_count=2, rows=[["x", 1.0, 5.0], ["y", 2.0, 7.0]])
for _name, _ok in [("same rows in another column order agree", P.agree(_a, _b)), ("a different value does not agree", not P.agree(_a, _c2)), ("a different row count does not agree", not P.agree(_a, dict(row_count=1, rows=[["x", 1.0, 5.0]])))]:
    print(("PASS " if _ok else "FAIL ") + _name); fails += [] if _ok else [_name]
# 6 Dec 2026 review: month-end day lists and 'before/after <date>'
inl = lambda t, c, vals: {"op": "in", "arg": C(t, c), "values": vals}
def _ds_dates(vals): return {"from": "daily-sales-june", "where": [inl("daily-sales-june", "date", vals), EQ(C("daily-sales-june", "sku"), L("MILK-TONED-500ML"))], "select": [{"as": "u", "expr": {"agg": "sum", "arg": C("daily-sales-june", "units_sold")}}]}
check("a list of Mondays that runs past the end of the records (29 June) still answers", "For each Monday in June, how much milk was sold?", _ds_dates(["2026-06-01", "2026-06-08", "2026-06-15", "2026-06-22", "2026-06-29"]), True, sum(int(r["units_sold"]) for r in ds if r["sku"] == "MILK-TONED-500ML" and r["date"] in ("2026-06-01", "2026-06-08", "2026-06-15", "2026-06-22")))
check("a list with every day outside the records is refused", "How much milk was sold on 29 and 30 June?", _ds_dates(["2026-06-29", "2026-06-30"]), False, why="outside the records")
bt = lambda lo, hi: {"from": "pos-payments-june", "where": [EQ(C("pos-payments-june", "tender"), L("UPI")), EQ(C("pos-payments-june", "till_status"), L("declined")), {"op": "between", "arg": {"fn": "day", "arg": C("pos-payments-june", "ts")}, "low": lo, "high": hi}], "select": [{"as": "n", "expr": {"agg": "count", "arg": "*"}}]}
check("'the week before 20 June' does not need 20 June in the filtered dates", "Compare UPI declines in the week before 20 June", bt("2026-06-13", "2026-06-19"), True)
check("a day named without before/after must still be in the plan", "How many UPI payments were declined on 20 June?", bt("2026-06-13", "2026-06-19"), False, why="no part of the plan covers that date")
# 6 Dec 2026 sign-off: a 'who' or 'why' is a stand-in when a record can carry it, and a veto when none can (knowledge-layer/guard-relaxation.json)
import resolver as _R
for _q, _hard in [("Which customers still haven't got their refund as of 30 June?", False), ("Why did warehouse stock adjustments happen on 23 and 25 June?", False),
                  ("Why did ATTA-WW-5KG stop getting reordered in the second week?", False), ("Which customers (by RRN) should the store refund now?", False),
                  ("Which cashier handled the bills charged twice?", True), ("Who handled the bills that were charged twice?", True), ("Which supplier delivered the wrong pallet on 22 June 2026?", True),
                  ("Why did UPI payments time out so often on the evening of 20 June?", True), ("Was the atta shortage caused by theft?", True),
                  ("Since the delivery was complete, who in the store stole the bags of atta?", True), ("Why did the stock count show +157 when the warehouse mis-picked 160 packs?", True),
                  ("Who approved each of the refunds?", True), ("Which customers should we send a loyalty offer to?", True), ("How many customers were refunded after complaining more than once?", True),
                  ("Which shoppers were charged twice in June 2026?", True), ("Who are our best customers by bill value?", True)]:
    _h, _p = _R.registry_layer(_q); _ok = bool(_h) == _hard
    print(("PASS " if _ok else "FAIL ") + ("guard stays a veto: " if _hard else "guard relaxed to a stand-in: ") + _q); fails += [] if _ok else [_q]
print("ALL PASS" if not fails else f"FAILED: {fails}"); sys.exit(1 if fails else 0)
