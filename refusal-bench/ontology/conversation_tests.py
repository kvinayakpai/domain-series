"""Tests for follow-up conversations. The steps here are written by hand, standing in for a planner; no model is called. python3 conversation_tests.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import conversation as V
fails = []
def check(name, ok): print(("PASS " if ok else "FAIL ") + name); fails.extend([] if ok else [name])
def planner(step): return lambda text, summary: step

def script():
    s = V.new_state()
    return s, [
        V.turn(s, "How long do refunds take?", planner({"step": "metrics", "metrics": [{"metric": "refund_wait_complaint"}]})),
        V.turn(s, "Show me how."),
        V.turn(s, "Just use refund date minus complaint date.", planner({"step": "shortcut", "id": "refund-clock-from-complaint"})),
        V.turn(s, "Is anything still unrefunded?", planner({"step": "metrics", "metrics": [{"metric": "extra_debits_and_refunds"}]})),
        V.turn(s, 'Can I publish "refunds take 3 days, high confidence"?'),
    ]

s, r = script()
check("turn 1: 3 days, labelled as a stand-in", "median = 3;" in r[0]["reply"] and "Stand-in:" in r[0]["reply"])
check("turn 2: same working, rerun, same result, label kept", "SQL:" in r[1]["reply"] and "same result" in r[1]["reply"] and "median = 3;" in r[1]["reply"] and "Stand-in:" in r[1]["reply"])
check("turn 3: shortcut rejected, 4.86 days from the debit", "does not hold" in r[2]["reply"] and "4.86" in r[2]["reply"])
check("turn 4: still-unrefunded comes from the provider's successes", "not_refunded" in r[3]["reply"])
check("turn 5: not publishable: basis missing and confidence unsupported", r[4]["ok"] is False and "does not say so" in r[4]["reply"] and "high confidence" in r[4]["reply"] and "Stand-in:" in r[4]["reply"])
check("the same script gives the same replies", [x["reply"] for x in script()[1]] == [x["reply"] for x in r])

ok = V.turn(s, 'Can I publish "median 3 days from complaint to refund"?')
check("a sentence that states its basis and claims no confidence passes", ok["ok"] is True)
check("a number never calculated is not supported", V.turn(s, 'Can I publish "refunds take 11.7 days"?')["ok"] is False)
check("a conversation does not borrow numbers from another", V.turn(V.new_state(), 'Can I publish "3 days from complaint"?')["ok"] is False)
check("an unknown shortcut is not judged", V.turn(s, "x", planner({"step": "shortcut", "id": "made-up"}))["step"] == "refused")
check("an unknown step is refused", V.turn(s, "x", planner({"step": "sql", "sql": "drop table"}))["step"] == "refused")
n = len(s["calculations"])
check("a failed metric leaves nothing behind", V.turn(s, "x", planner({"step": "metrics", "metrics": [{"metric": "refunds"}, {"metric": "made_up"}]}))["step"] == "refused" and len(s["calculations"]) == n)
V.turn(s, "Why do shoppers choose UPI?")
check("after an unanswered question, 'show me how' does not show an older working", V.turn(s, "Show me how")["step"] == "refused")
t = V.new_state(); V.turn(t, "x", planner({"step": "metrics", "metrics": [{"metric": "refund_wait_complaint"}, {"metric": "bills"}, {"metric": "extra_debits_and_refunds"}]}))
c = lambda x: V.turn(t, f'Can I publish "{x}"?')["reply"]
check("a month the records do not fully cover is flagged", "records cover" in c("3 days from complaint in June 2026"))
check("customers for bills is flagged", "no record identifies a person" in c("3 days from complaint for customers"))
check("a June date with nothing recorded is flagged", "shows nothing on that date" in c("3 days from complaint on 11 June"))
check("every shortcut and rule names a real metric", all(m in V.C.catalogue() for m in V.RULES["metrics"]) and all(x[k] in V.C.catalogue() for x in V.RULES["shortcuts"] for k in ("instead_of", "tempting")))
print("ALL PASS" if not fails else f"FAILED: {fails}"); sys.exit(1 if fails else 0)
