# What only a person can approve (Store 014 conversational layer)

Everything else is done and checked: all 313 benchmark replies are right or right refusals (213 right, 98 right refusals, 2 wrongly refused that wait on item 1), and three runs give one hash on all 837 replies. This file lists what is left, and each item needs a person's decision, not more engineering. Counts are from main after the 30 Nov 2026 review was applied. The 313-reply marks above were made before that application; 27 of 270 replies compared have changed since, with no answer turned into a refusal or the reverse.

## 1. Lost sales of 5 kg atta (Q002, Q299, and the ballpark in Q280)
- Today Q002 and Q299 are politely refused; a person who asks for a ballpark (Q280) gets a labelled estimate, from the metric `missed_sales_at_normal_rate`.
- That estimate is about 159 bags. The data generator's answer key for all of June (not used by the system) says 157 bags and 97.2 empty open hours (72 bags and 51.5 hours is only the late-June episode), so the estimate is within about 1.3%.
- Decided on 30 Nov 2026: keep the refusal for Q002 and Q299 and the ballpark only on request; do not restrict the estimate to audit-confirmed stretches (it would drop real empty hours). Still open: reword the Q299 refusal, which says "question 2".

## 2. Rules chosen here
Both were approved by Vinayak in the 30 Nov 2026 review: 20 times the usual gap (a rule of thumb for fast-moving staples) and the 7-day rule.

## 3. Reviewing the replies themselves
Nothing below is wrong as far as the checkers could tell; a checker is not a person who owns the store's numbers.
- **228 stored plans**, 144 reviewed (their replies are word for word what Vinayak approved on 30 Nov 2026). The other 84 changed after his review. A person approves one with `python3 refusal-bench/ontology/plan_cache.py review "<question>" "<name>"`. A reviewed plan survives `plan_cache.py clear`.
- **65 learned entries** (`knowledge-layer/learned.json`), 14 reviewed; **53 readings** (`knowledge-layer/readings.json`), none reviewed.
- **120 metrics** (of 138) are "proposed here from the recorded columns (owner to confirm)" in the semantic layer; 18 come from the ontology.
- **The gap list** (questions the records cannot answer) was only tested on the benchmark questions. A person should read it for questions the benchmark does not cover.

## 4. Outside this layer
- LinkedIn slips: the site mirrors LinkedIn, so those edits start there (see `claude/linkedin-sync-slips-2026-11-29.md` in the project).
