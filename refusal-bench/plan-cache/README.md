# Plan cache: stored plans for exact wordings

`accepted-plans.json` holds one stored plan per normalised question. `ontology/plan_cache.py` serves it. The answer path with no model at all is `ontology/deterministic_answer.py`: scope check, gap list, reading the meaning (`meaning.py`), the resolver, then a stored plan for this exact wording, else a refusal.

**Flow.** Normalise the question (case, quotes, punctuation, spaces; digits, %, . and / kept) and hash it. A stored plan is run by code, with no model call. A plan is used only if the logic it was accepted under is unchanged (logic fingerprint: the metrics' definitions, the knowledge layer's list of questions the records cannot answer, the ontology without its covered dates, the date rules). On the same records its reply must be the accepted one, or it is blocked. On new records (data fingerprint changed) the same steps run on the new records: the steps were accepted, not the numbers.

**Plan forms.** A checked JSON plan, `{"plans": [...]}` for several parts, `{"cannot": "..."}` for a model's refusal (written as a polite refusal by code), `{"gap": n}` (refuse outright using the knowledge layer's entry n), or `{"metric": "<id>", "settings": {...}}`: the id is looked up in the semantic layer and its SQL is run with the settings bound as values (a product, dates, a threshold), never pasted in.

**Who wrote the plans.** Each entry's `source` says so. The plans came from model panels and Claude agents; 33 are metric plans written by Claude after a checking agent's recomputation. Code checked every plan. No person has reviewed them.

**Status.** `checked` = code accepted it. Holds 313 plans; 63 are `{"gap": n}` refusals.

**Not covered.** A stored plan answers only its exact wording (after normalising). Another wording is answered only if the meaning reader or the resolver can read it; otherwise it is refused. See `results/answer-by-meaning/` for the fresh test.

Commands: `python3 ontology/plan_cache.py check | refresh | newrecords`; tests: `python3 ontology/plan_cache_tests.py`.
