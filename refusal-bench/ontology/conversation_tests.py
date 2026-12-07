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
sh = V.turn(s, "Show me how")
check("after an unanswered question, 'show me how' says so and shows the last answered working, not a new one", sh["step"] == "show" and sh["reply"].startswith("The last turn was not answered from a calculation") and "SQL:" in sh["reply"])
check("with nothing ever answered, 'show me how' is refused", V.turn(V.new_state(), "Show me how")["step"] == "refused")
t = V.new_state(); V.turn(t, "x", planner({"step": "metrics", "metrics": [{"metric": "refund_wait_complaint"}, {"metric": "bills"}, {"metric": "extra_debits_and_refunds"}]}))
c = lambda x: V.turn(t, f'Can I publish "{x}"?')["reply"]
check("a month the records do not fully cover is flagged", "records cover" in c("3 days from complaint in June 2026"))
check("customers for bills is flagged", "no record identifies a person" in c("3 days from complaint for customers"))
check("a June date with nothing recorded is flagged", "shows nothing on that date" in c("3 days from complaint on 11 June"))
check("every shortcut and rule names a real metric", all(m in V.C.catalogue() for m in V.RULES["metrics"]) and all(x[k] in V.C.catalogue() for x in V.RULES["shortcuts"] for k in ("instead_of", "tempting")))
# a metric that cannot be set by product covers all products: say so when a product is named
w = V.new_state()
two = V.turn(w, "shelf availability for atta 5kg", planner({"step": "metrics", "metrics": [{"metric": "osa"}, {"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"]}}]}))["reply"]
check("a metric with no product setting is labelled all products when another metric names a product", "Scope: osa cannot be set by product" in two and "Scope: forecast_vs_sales" not in two)
one = V.turn(V.new_state(), "osa for ATTA-WW-5KG", planner({"step": "metrics", "metrics": [{"metric": "osa"}]}))["reply"]
check("the same label when the user names the product's code", "Scope: osa" in one)
none = V.turn(V.new_state(), "overall shelf availability", planner({"step": "metrics", "metrics": [{"metric": "osa"}]}))["reply"]
check("no scope label when no product is named", "Scope:" not in none)
# a limit is judged against the longest value, not a median that rounds to the same number
L = V.new_state(); V.turn(L, "x", planner({"step": "metrics", "metrics": [{"metric": "refund_wait_debit"}]}))
lim = V.turn(L, 'Can I publish "all UPI refunds are done within 5 days of the debit"?')
check("a limit below the longest wait is not supported", lim["ok"] is False and "not supported as a limit" in lim["reply"] and "7.8" in lim["reply"])
check("a limit at or above the longest wait is not flagged as one", "not supported as a limit" not in V.turn(L, 'Can I publish "refunds are done within 9 days of the debit"?')["reply"])
check("a limit with no longest value calculated is flagged", V.turn(V.new_state(), 'Can I publish "refunds are done within 5 days"?')["ok"] is False)
# 6 Dec 2026 review: the follow-ups the fresh conversation run got wrong
f = V.new_state()
f1 = V.turn(f, "refunds for the debits of 20 June only", planner({"step": "metrics", "metrics": [{"metric": "refund_wait_debit", "settings": {"window": ["2026-06-20", "2026-06-20"]}}]}))["reply"]
check("refund wait can be set to the dates of the debit", "median = 4.94" in f1 and "n = 9" in f1)
g = V.turn(V.new_state(), "forecast accuracy for atta 5kg in the week of 15 June", planner({"step": "metrics", "metrics": [{"metric": "forecast_wmape", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-15", "2026-06-21"]}}]}))["reply"]
check("forecast error can be set by product and by dates, with no scope label", "31.2" in g and "Scope:" not in g)
u = V.turn(V.new_state(), "UPI success excluding the 20th", planner({"step": "metrics", "metrics": [{"metric": "upi_success_provider", "settings": {"exclude_dates": ["2026-06-20"]}}]}))["reply"]
check("provider success rate can leave a day out (96.13 without 20 June)", "96.13" in u and "days left out: 2026-06-20" in u)
bad = V.turn(V.new_state(), "x", planner({"step": "metrics", "metrics": [{"metric": "upi_success_provider", "settings": {"exclude_dates": ["20 June"]}}]}))
check("a left-out day must be written yyyy-mm-dd", bad["step"] == "refused")
q = V.new_state(); V.turn(q, "22 june delivery, was it perfect?"); V.turn(q, "x", planner({"step": "metrics", "metrics": [{"metric": "otif_delivery"}]}))
c5 = V.turn(q, "how sure are you its short and not just a counting mistake", planner({"step": "metrics", "metrics": [{"metric": "short_notice_lines"}]}))["reply"]
check("a follow-up about the 22 June delivery goes to the warehouse's corrections, not the 10 and 12 June short lines", "notice_lines_vs_dc_corrections" in c5 or "SHP-260622" in c5)
check("how sure: no confidence score is assigned", "No confidence score is assigned" in c5)
p4 = V.turn(V.new_state(), "can u show the 22 June pallet weight vs what the notice said", planner({"step": "metrics", "metrics": [{"metric": "pallet_tare"}]}))["reply"]
check("pallet weight against the notice goes to the notice lines against the corrections (723.7 kg and 563.7 kg)", "723.7" in p4 and "563.7" in p4 and "not weighed" in p4)
o = V.turn(V.new_state(), "OTIF and on-time together", planner({"step": "metrics", "metrics": [{"metric": "otif_delivery"}, {"metric": "otif_line"}, {"metric": "on_time"}]}))["reply"]
check("OTIF per delivery, per line and on-time side by side carry the entry that says why they differ", "What the records show: OTIF depends on what is counted" in o)
# C08: accuracy asked in turn 1; the week follow-up proposes forecast_vs_sales only
w = V.new_state()
V.turn(w, "whats the forecast accuracy for atta 5kg in june", planner({"step": "metrics", "metrics": [{"metric": "forecast_wmape", "settings": {}}, {"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"]}}]}))
wk = V.turn(w, "what about only the week of 15 june", planner({"step": "metrics", "metrics": [{"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-15", "2026-06-21"]}}]}))["reply"]
check("C08-2: the accuracy follow-up also carries forecast_wmape for the week and the product (31.2)", "value = 31.2" in wk and "forecast_units = 160.83" in wk)
check("C08-2: the net bias figure is labelled as bias, not accuracy, and as a stand-in", "net forecast bias against recorded sales (not accuracy) is a stand-in for forecast accuracy against demand" in wk)
check("C08-2: the wmape stand-in label is kept", "forecast error against recorded sales is a stand-in for forecast error against demand" in wk)
nb = V.turn(V.new_state(), "forecast against sales for atta 5kg", planner({"step": "metrics", "metrics": [{"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"]}}]}))["reply"]
check("forecast_vs_sales alone is labelled net bias and is not given a wmape", "net forecast bias against recorded sales (not accuracy)" in nb and "value =" not in nb)
c = V.new_state()
V.turn(c, "forecast error for atta 5kg", planner({"step": "metrics", "metrics": [{"metric": "forecast_wmape", "settings": {"product": ["ATTA-WW-5KG"]}}]}))
cc = V.turn(c, "and the week of 15 june", planner({"step": "metrics", "metrics": [{"metric": "forecast_wmape", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-15", "2026-06-21"]}}]}))["reply"]
check("a follow-up that reruns a metric with new dates keeps its stand-in label", "Stand-in: forecast error against recorded sales" in cc)

print("ALL PASS" if not fails else f"FAILED: {fails}"); sys.exit(1 if fails else 0)
