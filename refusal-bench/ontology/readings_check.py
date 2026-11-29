"""Every reading's numbers must be printed in its reply. Prints the entries that fail.   python3 readings_check.py"""
import json, sys
from pathlib import Path
import plan_cache as C
import deterministic_answer as D
bad = 0
for e in C.reading_registry().values():
    base = D._answer(e["question"])
    if base["decision"] != "answer": print(e["benchmark_id"], "base reply is not an answer:", base["source"]); bad += 1; continue
    miss = C.reading_numbers_missing(e["question"], e, base["reply"])
    if miss: print(e["benchmark_id"], "numbers not printed:", miss); bad += 1
for e in C.learned_registry().values():
    if not e.get("reading"): continue
    e2 = {k: v for k, v in e.items() if k != "reading"}
    r, reply = C.run_learned(e["question"], e2)
    if r["decision"] != "answer": print(e["benchmark_id"], "learned entry does not answer"); bad += 1; continue
    miss = C.reading_numbers_missing(e["question"], dict(e, also_show=[]), reply)
    if miss: print(e["benchmark_id"], "numbers not printed:", miss); bad += 1
print("readings:", len(C.reading_registry()), "failing:", bad)
