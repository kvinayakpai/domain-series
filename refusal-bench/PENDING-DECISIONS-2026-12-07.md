# Store 014: Pending Decisions (7 Dec 2026)

Reviewer: Vinayak. Write your choice after "Decision:" on each item and send the file back.
State: PR #120 is open, CI green, not merged. Main is unchanged.

---

## 1. Merge PR #120
What it holds: four-view OTIF metric, who/why guard relaxation, tests, new reply hash `f1d1a6c2e255e0a8` (was `e59ca1b0e4eff73e`), counts 150 to 151 metrics.
Options: Merge / Hold / Change first.
Decision: ______

## 2. Refund-by-RRN stored plan (Q208): approve the new reply?
Question: "Which customers (by RRN) should the store refund now, without waiting for a complaint?"
Before: your earlier approval covered the old reply. After the relaxation the reply changed: it lists 26 extra-debit RRNs with amounts and adds a stand-in note ("no table identifies a customer; bills and RRNs are the handle").
The plan is stored as checked by code. Your earlier review mark was removed because the reply changed.
Options: Approve (record your name) / Reject (remove the plan, question refuses again) / Reword the stand-in note.
Decision: ______

## 3. The seven questions the relaxation changes
Only the ones below change classification. Replaying stored planner plans, only M20 now answers; the rest still refuse because the two planners disagree. No trap question changes.

| Id | Question | Result now | Your call |
|---|---|---|---|
| M12 | which customers still haven't got their refund as of 30 June | still refused (planners disagree) | keep / run planners |
| M20 | Why did warehouse stock adjustments happen on 23 and 25 June | answers: two adjustments with their recorded reasons (short pick: slot count variance; cycle count variance) | approve / reject |
| P05 | List all customers charged twice in June with bill ids and amounts | still refused | keep / run planners |
| W07 | Why did ATTA-WW-5KG stop getting reordered in the second week? | still refused | keep / run planners |
| Q202, Q206, Q208 | benchmark v2 | Q208 above; Q202 and Q206 change classification only | keep |

Decision on M20: ______
Decision on running planners (Opus and Sonnet) on M12, P05, W07 to see whether the relaxation lets them agree: Yes / No ______

## 4. C08-2 forecast accuracy (still wrong in the 40-turn run)
Turn: "what about only the week of 15 june" after a question on atta 5 kg forecast accuracy.
Reply gives forecast vs sales: forecast 160.83, sold 172, -6.5%. The checker says this is net bias, not accuracy (accuracy for that week needs a per-day error measure).
Cause: the model-proposed step chose forecast_vs_sales instead of an accuracy metric for the product and week. Code cannot correct a wrong but valid step.
Options:
A) Add a product-and-window WMAPE metric so the follow-up can be answered as accuracy.
B) Make the reply say "this is bias, not accuracy" whenever the question asks for accuracy.
C) Leave as a known limit.
Decision: ______

## 5. Decks and published numbers
Deck source files and posts now say 151 metrics, 133 derived, 12 added on 6 and 7 Dec, and the new hash. The .pptx decks are not rebuilt.
Options: Rebuild decks now / Rebuild at the next content change / Leave.
Decision: ______

## 6. Housekeeping
a) Add today's decisions and results to the project doc.  Yes / No ______
b) Google Doc sign-off: remove stray `\*` and bold marks left by the markdown import in tables.  Yes / No ______
c) The sign-off .docx in the repo folder is untracked. Commit it / Leave local ______

## 7. Still outside scope (no decision needed, recorded as limits)
NVIDIA model runs (no key), a second store or month, questions from outside the project, other operating systems and processors. Second human reviewer deferred.

---

Signed: ____________   Date: ____________
