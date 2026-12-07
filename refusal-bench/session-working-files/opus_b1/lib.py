import json

def c(t, col): return {"col": f"{t}.{col}"}
def L(v): return {"lit": v}
def R(n): return {"ref": n}
def day(n): return {"fn": "day", "arg": n}
def hour(n): return {"fn": "hour", "arg": n}
def fabs(n): return {"fn": "abs", "arg": n}
def rnd(n): return {"fn": "round", "arg": n}
def db(a, b): return {"fn": "days_between", "args": [a, b]}
def hb(a, b): return {"fn": "hours_between", "args": [a, b]}
def op(o, a, b): return {"op": o, "args": [a, b]}
def agg(f, a="*"): return {"agg": f, "arg": a}
def eq(a, b): return {"op": "=", "args": [a, b if isinstance(b, dict) else L(b)]}
def ne(a, b): return {"op": "!=", "args": [a, b if isinstance(b, dict) else L(b)]}
def cmp(o, a, b): return {"op": o, "args": [a, b if isinstance(b, dict) else L(b)]}
def isin(a, vals): return {"op": "in", "arg": a, "values": vals}
def btw(a, lo, hi): return {"op": "between", "arg": a, "low": lo, "high": hi}
def OR(*cs): return {"op": "or", "args": list(cs)}
def AND(*cs): return {"op": "and", "args": list(cs)}
def notnull(a): return {"op": "not_null", "arg": a}
def isnull(a): return {"op": "is_null", "arg": a}
def S(name, expr): return {"as": name, "expr": expr}
def J(table, on, type="inner"): return {"table": table, "type": type, "on": on}
def OB(name, d="asc"): return {"by": name, "dir": d}

def plan(frm, select, layer, covers, where=None, joins=None, group_by=None,
         having=None, order_by=None, limit=None):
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

def multi(*ps): return {"plans": list(ps)}
def cannot(msg): return {"cannot": msg}

JUNE = ("2026-06-01", "2026-06-30")
MAY = ("2026-05-01", "2026-05-31")
A5 = "ATTA-WW-5KG"; A1 = "ATTA-WW-1KG"; A10 = "ATTA-WW-10KG"
ATTA = [A1, A5, A10]
TM = "MILK-TONED-500ML"; FC = "MILK-FC-500ML"
DS = "daily-sales-june"; POS = "pos-lines-may-june"; PAY = "pos-payments-june"
AUD = "shelf-audits-june"; BOOK = "inventory-book-june"; WO = "write-offs-june"
SC = "stock-counts-june"; DCA = "dc-stock-adjustments-june"; FC_T = "forecasts-june"
GR = "goods-receipts-june"; SNL = "shipping-notice-lines-june"; PR = "products"
SH = "shipments-june"; FD = "fresh-deliveries-june"

def ds_june(sku):
    return [eq(c(DS, "sku"), sku), btw(c(DS, "date"), *JUNE)]
