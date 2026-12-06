# Fresh questions and a model-proposed conversation run (6 Dec 2026)

Written by Claude agents that were told not to open the code, the question sets or the answer keys. Replies come from the no-model answer path on main (reply hash 66a3f275b74916eb).

## 135 fresh questions (manager.json, payments.json, warehouse.json; replies.json)
The answer path answered 1 and refused 134. Blind checkers (Claude, from the raw CSV files only) gave: right 0, right refusal 29, partly right 1 (W31, a count of 0 for "pallets above 2" where the question also asked for an average), wrong 0, wrongly refused 105 (verdict-M, -P, -W). The checkers recomputed only some figures; most "wrongly refused" verdicts rest on the needed columns existing, and several are judgement calls (the checkers say so in their notes). Read the finding as: no wrong answer, and very low coverage on unseen wording.

## 40 conversation turns (convos.json, steps.json, conv-replies.json, verdict-conv.json)
One Claude agent wrote 10 conversations, another proposed one step per turn from the metric catalogue, and conversation.py checked and ran each step with no model call. Checker verdicts: right 19, right refusal 7, partly right 6, wrongly refused 5, wrong 3.
The 3 wrong, and what they show:
- C05 turn 4: the proposed metric (short_notice_lines) was valid but not the one the conversation was about. Code checks a step's form, not whether it fits the conversation.
- C08 turn 1: forecast_wmape cannot be set by product, so it ran for all products and the reply did not say so next to an atta question. A reply gap in the code.
- C10 turn 4: the publishing check found the number 5 in a metric and suggested only a wording fix, though "all refunds within 5 days" is false (the longest wait is longer, and some debits were never refunded). The check looks at numbers and wording, not at whether the sentence is true.
Nothing here was fixed in code: a reply change would change the recorded hash and needs the owner's approval.

## Two-planner path on the same 135 questions (planner-path/)
Opus and Sonnet agents each wrote a plan per question (planner_instructions_v4.txt, plans/), and code checked each plan and required the two to agree (planner.answer_by_plans; no model call at run time).
Answered 53, refused 82 (Opus alone would have answered 98, Sonnet alone 95). Blind checkers recomputed every answered figure from the CSV files: right 40, partly right 12, wrong 1 (W40). Refusals: 25 right refusals, 57 judged wrongly refused (judgement calls among them, as the notes say). Coverage rose from 1 to 53 of 135 with no more than one wrong answer.
The wrong one, W40: both planners compared June orders with receipts that include a 1 June delivery for a May order, so one product shows 165 cases received against 152 ordered and the short lines are hidden. The plan was valid and the two plans agreed, so neither check caught it: code checks a plan's form, and agreement does not prove meaning.

## After the agreement fix (planner-path/plan-results-after-agreement-fix.json)
Why the 57 wrongly refused stayed refused: of the 57, 30 were two planners that both answered but disagreed, 11 had only one plan pass the code checks, 3 had both refused by code, and 13 were refused by the knowledge layer's rules (who, why, not recorded), which is the owner's design. Reading the disagreements, most were real: at least one plan answered a different question (OTIF as a delivery count, "by week" returning days, a filter on the wrong column).
One was a code defect: `planner.agree` paired rows by sorting, so two plans with the same rows in another column order did not agree (W26). It now pairs rows by their values in any column order (planner_tests has three new cases). Effect on the 135: 53 answered before, 54 after; only W26 changed, and the first attempt at the fix (sorting by all values) flipped five right answers to refusals, so it was replaced. The 837-reply hash is unchanged.
`planner-path/review-pack.md` lists the 43 refusals that are planner disagreements or code refusals, each with both plans in words and their results, for the owner to approve a plan or leave the question refused. Nothing in it is stored or approved.
