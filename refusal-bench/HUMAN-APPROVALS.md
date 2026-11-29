# What only a person can approve (Store 014 conversational layer)

Everything else is done and checked: all 313 benchmark replies are right or right refusals (213 right, 98 right refusals, 2 wrongly refused that wait on item 1), and three runs give one hash on all 837 replies. This file lists what is left, and each item needs a person's decision, not more engineering. Counts are from main on 30 Nov 2026; if a review is applied (see PR 91), they change.

## 1. Lost sales of 5 kg atta (Q002, Q299, and the ballpark in Q280)
- Today Q002 and Q299 are politely refused; a person who asks for a ballpark (Q280) gets a labelled estimate, from the metric `missed_sales_at_normal_rate`.
- That estimate is about 159 bags. The data generator's answer key (not used by the system) says 72 bags and about 51 empty hours, so the estimate is about twice too high: it counts hours before the shelf was empty and uses the average hourly rate.
- Decide: (a) keep the refusal for Q002 and Q299, and keep the ballpark only on request; or (b) tighten the method (for example count only long no-sale stretches that a shelf audit found empty, and state a range) and then let Q002, Q299 and Q280 use it.

## 2. Rules chosen here, for a person to review
Each is written next to the learned entries that use it (`why` in `knowledge-layer/learned.json`).
- **20 times the usual gap** marks a long stretch without a sale (`no_sale_runs`, Q059, Q303, Q305). On these records it separates stretches of 26 times and more from ordinary quiet hours of 16 and less. Is 20 the right line?
- **7 days** after the store booked a line is how long a warehouse correction can mirror it (`notice_lines_vs_dc_corrections`, Q092, Q142, Q155).

## 3. Reviewing the replies themselves
Nothing below is wrong as far as the checkers could tell; a checker is not a person who owns the store's numbers.
- **252 stored plans**, 0 reviewed. A person approves one with `python3 refusal-bench/ontology/plan_cache.py review "<question>" "<name>"`. A reviewed plan survives `plan_cache.py clear`.
- **58 learned entries** (`knowledge-layer/learned.json`) and **60 readings** (`knowledge-layer/readings.json`), each with `reply_reviewed_by_a_person: false`. Set it to true after reading the reply.
- **118 metrics** (of 136) are "proposed here from the recorded columns (owner to confirm)" in the semantic layer; 18 come from the ontology.
- **The gap list** (questions the records cannot answer) was only tested on the benchmark questions. A person should read it for questions the benchmark does not cover.

## 4. Outside this layer
- LinkedIn slips: the site mirrors LinkedIn, so those edits start there (see `claude/linkedin-sync-slips-2026-11-29.md` in the project).
