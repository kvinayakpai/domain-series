# All 313 questions through the plan-cache process (28 Nov 2026, second run)

Process: normalise the question, look up its accepted plan, code runs it, code writes the reply. The model is not called at answer time.

- Plans: 269 from the earlier panel winners, 44 new (the 22 the panel had refused, plus the 22 added in benchmark v2). The 44 were planned once by a Claude agent given only the v4 planner prompt, and accepted by code.
- New rule: a question on the knowledge layer's list of 63 the records cannot answer is refused outright, with the knowledge layer's reason and what would have to be recorded (plan form `{"gap": n}`). 41 of the 63 had been answered with partial evidence; all 41 now refuse. All 63 refuse.
- Two full runs in separate processes (different hash seeds): all 313 replies identical word for word, all from the cache. 232 answered, 81 refused. 63 of the 232 answers carry a "not recorded" or stand-in note.
- Verification of the 44 new plans (two independent agents, from the CSVs only; files in verification-of-44/): 40 correct refusals, 1 correct answer (Q021), 3 wrongly refused.
  - Q102 (days book stock differed from previous close) and Q224 (seconds between attempt 1 and 2): the records can answer; the plan language cannot self-join, count seconds or compare with the previous day.
  - Q299 (what stockouts cost): a rough lost-revenue stand-in exists (verifier: about INR 38,955), but the new gap rule refuses it.
- The 269 earlier plans were not re-verified here.
