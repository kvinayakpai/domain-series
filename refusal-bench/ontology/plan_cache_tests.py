"""Tests for the plan cache: same question, same plan, same answer. python3 plan_cache_tests.py"""
import json, sys, copy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import plan_cache as C
fails = []
def check(name, ok): print(("PASS " if ok else "FAIL ") + name); fails.extend([] if ok else [name])

q = "How many UPI refunds did Store 014 make in June 2026?"
check("case, punctuation, smart quotes and spaces do not change the key", len({C.key_of(x) for x in [q, q.lower(), q.replace("?", ""), "  How many  UPI refunds did Store 014 make in June 2026 ??", "How many UPI refunds did Store 014’s make in June 2026?".replace("’s", "")]}) == 1)
check("a different month is a different key", C.key_of(q) != C.key_of(q.replace("June", "May")))
check("a different number is a different key", C.key_of("bills above 2000 rupees") != C.key_of("bills above 2500 rupees"))
check("1.5 and 15 are different keys", C.key_of("units of 1.5 kg") != C.key_of("units of 15 kg"))

plan_a = {"metric": "upi_attempts"}; plan_b = {"metric": "upi_decline"}
calls = []
def flaky(question):
    calls.append(question); return plan_a if len(calls) == 1 else plan_b      # a model that changes its mind on the second run
c = {"entries": {}}
r1 = C.answer("How many UPI payments did the tills attempt in June?", plan_fn=flaky, cache=c)
r2 = C.answer("how many upi payments did the tills attempt in june", plan_fn=flaky, cache=c)
r3 = C.answer("How many UPI payments did the tills attempt in June??", plan_fn=flaky, cache=c)
check("first ask plans once", r1["source"] == "planned" and len(calls) == 1)
check("later asks come from the cache and never call the model", r2["source"] == "cache" and r3["source"] == "cache" and len(calls) == 1)
check("the answer is identical every time, word for word", r1["reply"] == r2["reply"] == r3["reply"])
check("the metric's fixed SQL gave the known number (19166 UPI attempts)", "19166" in r1["reply"])

r = C.run_metric("x", "otif_delivery"); check("metric plan runs the catalogue's SQL (OTIF 22 of 25)", r["decision"] == "answer" and r["rows"][0][:2] == [22, 25])
check("an invented metric id is refused", C.run_metric("x", "drop table pos_lines")["decision"] == "no_record")
check("a metric plan cannot carry SQL: only the id is read", C.run_metric("x", "upi_attempts")["sql"] == C.catalogue()["upi_attempts"]["sql"])

e = c["entries"][C.key_of("How many UPI payments did the tills attempt in June?")]
bad = copy.deepcopy(c); bad["entries"][C.key_of("How many UPI payments did the tills attempt in June?")]["reply_fingerprint"] = "0000"
rb = C.answer("How many UPI payments did the tills attempt in June?", cache=bad)
check("if a stored plan stops giving its accepted answer, it is blocked, not guessed", rb["source"] == "cache-mismatch" and rb["reply"].startswith(C.PREFIX))
newrec = copy.deepcopy(c); newrec["entries"][C.key_of("How many UPI payments did the tills attempt in June?")]["data_fingerprint"] = "old"
rs = C.answer("How many UPI payments did the tills attempt in June?", cache=newrec)
check("if the records changed, the accepted steps run on the new records (not blocked, not re-planned)", rs["source"] == "cache, new records" and "19166" in rs["reply"])
oldlogic = copy.deepcopy(c); oldlogic["entries"][C.key_of("How many UPI payments did the tills attempt in June?")]["logic_fingerprint"] = "old"
rs = C.answer("How many UPI payments did the tills attempt in June?", cache=oldlogic)
check("if the logic changed, the stored plan waits for refresh (no planner: polite refusal)", rs["source"] == "none" and rs["reply"].startswith(C.PREFIX))
rn = C.answer("Which cashier was fastest?", plan_fn=None, cache={"entries": {}})
check("a new question with no planner is refused politely", rn["decision"] == "no_record" and rn["reply"].startswith(C.PREFIX))
rc = C.answer("Why do shoppers choose UPI?", plan_fn=lambda q: {"cannot": "no table records why shoppers choose a way to pay"}, cache={"entries": {}})
check("a model's 'cannot' becomes a code-written polite refusal", rc["decision"] == "no_record" and rc["reply"].startswith(C.PREFIX))

g = C.run_gap("x", 1)
check("a gap plan refuses outright, with the knowledge layer's reason and what would be needed", g["decision"] == "no_record" and g["message"].startswith(C.PREFIX) and "would need" in g["message"])
check("an unknown gap number is refused", C.run_gap("x", 9999)["decision"] == "no_record")
rg = C.answer("What did stockouts cost?", plan_fn=lambda q: {"gap": 17}, cache={"entries": {}})
check("a gap plan is stored and served from the cache", rg["decision"] == "no_record" and rg["source"] == "planned")
gq = next(iter(C.gap_registry()))
rl = C.answer(gq, plan_fn=lambda q: (_ for _ in ()).throw(AssertionError("model called")), cache={"entries": {}})
check("a question on the knowledge layer's gap list is refused outright without calling the model", rl["decision"] == "no_record" and rl["source"] == "gap-list")
atta = ["ATTA-WW-10KG", "ATTA-WW-1KG", "ATTA-WW-5KG"]
rk = C.run_metric("x", "units_and_weight_sold", {"product": atta, "window": ["2026-06-01", "2026-06-30"]})
check("a metric with settings: atta in June is 1680 packs and 6531 kg", rk["decision"] == "answer" and rk["rows"][-1][1:] == [1680.0, 6531.0])
check("settings are bound, never pasted into the SQL", not any(x in rk["sql"] for x in atta + ["2026-06"]))
rd = C.run_metric("x", "units_per_day", {"product": ["ATTA-WW-5KG"], "window": ["2026-05-01", "2026-06-30"]})
check("the days in a period are worked out from the dates, cut to what the records cover (56 days)", rd["rows"][0][2] == 56 and any("2026-05-04" in x for x in rd["setting_lines"]))
check("a setting the metric does not take is refused", C.run_metric("x", "otif_delivery", {"product": atta})["decision"] == "no_record")
check("a value the question must give is never filled in by default", C.run_metric("x", "upi_fee_estimate", {"above": 2000})["decision"] == "no_record")
check("dates outside the records are refused", C.run_metric("x", "units_per_day", {"window": ["2026-03-01", "2026-03-31"]})["decision"] == "no_record")
import deterministic_answer as D
same = [D.answer(x) for x in ["What was the OTIF in June 2026?", "What was Store 014's OTIF from the warehouse in June?", "OTIF for June 2026?"]]
check("three wordings of one metric question give one reply, byte for byte", len({x["reply"] for x in same}) == 1 and all(x["source"] == "meaning" for x in same))
bills = [D.answer(x) for x in ["How many bills did Store 014 ring up in June 2026?", "How many bills were rung up in June 2026?"]]
check("two wordings of the bills question give the same number (30077), not 30077 and 13851", all("30077" in x["reply"] for x in bills) and not any("13851" in x["reply"] for x in bills))
check("a word the layers do not define stops the meaning reader (no guess)", "why" in __import__("meaning").read("What was the OTIF in June 2026 for the night shift?"))
full = C.load()
if full["entries"]:
    h1 = [C.fingerprint(C.answer(v["question"], cache=full)["reply"]) for v in full["entries"].values()]
    h2 = [C.fingerprint(C.answer(v["question"], cache=full)["reply"]) for v in full["entries"].values()]
    check(f"all {len(h1)} stored questions replay to identical answers, twice", h1 == h2 and all(C.stored(v["question"], full)["source"] == "cache" for v in full["entries"].values()))
LQ = list(C.learned_registry().values())
empty = [D.answer(e["question"], cache={"entries": {}}) for e in LQ]
withcache = [D.answer(e["question"]) for e in LQ]
check(f"the {len(LQ)} questions the knowledge layer learned from checks are answered from it with an empty plan cache, the same as with the full one",
      len(LQ) > 0 and all(x["source"] == "knowledge-learned" and x["decision"] == "answer" for x in empty) and [x["reply"] for x in empty] == [x["reply"] for x in withcache])
check("a learned question never reaches the planner", all(C.answer(e["question"], plan_fn=lambda q: (_ for _ in ()).throw(AssertionError("model called")), cache={"entries": {}})["source"] == "knowledge-layer learned" for e in LQ))
_c = {"entries": {"a": {"question": "q1", "plan": {}, "reviewed_by": "Vinayak"}, "b": {"question": "q2", "plan": {}}, "c": {"question": "q3", "plan": {}, "reviewed_by": ""}}}
_kept, _removed = C.clear_unreviewed(_c)
check("a clear removes the plans nobody reviewed and keeps the reviewed ones", (_kept, _removed) == (1, 2) and list(_c["entries"]) == ["a"])
check("no question is both on the gap list and learned", not set(C.gap_registry()) & set(C.learned_registry()))
check("every gap a learned entry points to is in the knowledge layer", all(C.gap_entry(e["records_do_not_show"]["gap_n"]) if "gap_n" in e["records_do_not_show"] else (e["records_do_not_show"].get("why_not") and e["records_do_not_show"].get("would_answer_it")) for e in LQ if e["records_do_not_show"]))
print("ALL PASS" if not fails else f"FAILED: {fails}"); sys.exit(1 if fails else 0)
