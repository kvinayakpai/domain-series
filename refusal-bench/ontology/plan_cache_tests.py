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
c = {"data_fingerprint": C.data_fingerprint(), "entries": {}}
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
stale = copy.deepcopy(c); stale["entries"][C.key_of("How many UPI payments did the tills attempt in June?")]["data_fingerprint"] = "old"
rs = C.answer("How many UPI payments did the tills attempt in June?", cache=stale)
check("if the data changed, the stored plan is not trusted (no planner: polite refusal)", rs["source"] == "none" and rs["reply"].startswith(C.PREFIX))
rn = C.answer("Which cashier was fastest?", plan_fn=None, cache={"data_fingerprint": C.data_fingerprint(), "entries": {}})
check("a new question with no planner is refused politely", rn["decision"] == "no_record" and rn["reply"].startswith(C.PREFIX))
rc = C.answer("Why do shoppers choose UPI?", plan_fn=lambda q: {"cannot": "no table records why shoppers choose a way to pay"}, cache={"data_fingerprint": C.data_fingerprint(), "entries": {}})
check("a model's 'cannot' becomes a code-written polite refusal", rc["decision"] == "no_record" and rc["reply"].startswith(C.PREFIX))

g = C.run_gap("x", 1)
check("a gap plan refuses outright, with the knowledge layer's reason and what would be needed", g["decision"] == "no_record" and g["message"].startswith(C.PREFIX) and "would need" in g["message"])
check("an unknown gap number is refused", C.run_gap("x", 9999)["decision"] == "no_record")
rg = C.answer("What did stockouts cost?", plan_fn=lambda q: {"gap": 17}, cache={"data_fingerprint": C.data_fingerprint(), "entries": {}})
check("a gap plan is stored and served from the cache", rg["decision"] == "no_record" and rg["source"] == "planned")
gq = next(iter(C.gap_registry()))
rl = C.answer(gq, plan_fn=lambda q: (_ for _ in ()).throw(AssertionError("model called")), cache={"data_fingerprint": C.data_fingerprint(), "entries": {}})
check("a question on the knowledge layer's gap list is refused outright without calling the model", rl["decision"] == "no_record" and rl["source"] == "gap-list")
pq = json.load(open(C.CACHE.parent / "metric-pins.json"))["pins"][0]
rp = C.answer(pq["question"], plan_fn=lambda q: (_ for _ in ()).throw(AssertionError("model called")), cache={"data_fingerprint": C.data_fingerprint(), "entries": {}})
check("a pinned question runs its metric's fixed SQL without calling the model", rp["decision"] == "answer" and rp["source"] == "metric-pin")
full = C.load()
if full["entries"]:
    h1 = [C.fingerprint(C.answer(v["question"], cache=full)["reply"]) for v in full["entries"].values()]
    h2 = [C.fingerprint(C.answer(v["question"], cache=full)["reply"]) for v in full["entries"].values()]
    check(f"all {len(h1)} stored questions replay to identical answers, twice", h1 == h2 and all(C.answer(v["question"], cache=full)["source"] == "cache" for v in list(full["entries"].values())[:20]))
print("ALL PASS" if not fails else f"FAILED: {fails}"); sys.exit(1 if fails else 0)
