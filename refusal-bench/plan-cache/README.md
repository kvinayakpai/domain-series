# Plan cache: same question, same plan, same answer

`accepted-plans.json` holds one frozen plan per normalised question. `ontology/plan_cache.py` serves it.

**Flow.** Normalise the question (case, quotes, punctuation, spaces; digits, %, . and / kept) and hash it. Hit with matching data fingerprint: run the stored plan in code, no model call, and confirm the reply fingerprint is the accepted one. Miss: the model plans once, code checks and runs the plan, and if it is accepted it is stored and served from then on.

**Plan forms.** A checked JSON plan (as before), `{"plans": [...]}` for several parts, `{"cannot": "..."}` for a model's refusal (written as a polite refusal by code), `{"gap": n}` (refuse outright using the knowledge layer's entry n), or `{"metric": "<id>"}`: the id is looked up in the semantic layer and its fixed SQL is run. The model never supplies SQL for a metric.

**Fail closed.** If a stored plan no longer gives its accepted reply, the question is blocked until a person re-accepts it. If the data or the semantic layer changed (data fingerprint), the stored plan is not trusted.

**Status.** `checked` = code accepted it. `verified` = a separate verifier agrees the answer is right (not yet set; 0 of 269). Holds 313 plans: 269 from the panel's winners and 44 new; 63 are `{"gap": n}` refusals; two are metric plans from approved pins (`metric-pins.json`). On a miss, code checks the gap list and the pins before asking a model.

**Not covered yet.** A paraphrase that normalises to a different key is planned again and may get a different plan. The 22 questions added in benchmark v2 and the questions the panel refused have no stored plan.

Commands: `python3 ontology/plan_cache.py seed | check`; tests: `python3 ontology/plan_cache_tests.py`.
