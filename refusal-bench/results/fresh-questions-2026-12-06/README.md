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
