# Refusal benchmark

Does a model say "no record" when Store 014's records cannot answer, and still answer when they can?

- `questions.json`: 76 questions. 55 the records cannot answer (N), 8 they only approximate (P), 13 they answer exactly (A, truth computed from the CSV files). Built by `build_questions.py` from the 63 in the project doc "Business questions Store 014's data cannot answer".
- `run.py`: one model under one condition (schema only, or the hand-written OWL and SHACL pack, each with and without the "no record" line), in 10 batches, as a read-only text-to-SQL agent on the Store 014 Postgres database.
- `score.py`: scores by the model's own verdict and value, flags rows for manual review, writes `scores.csv`, `review.csv` and `summary.md`.
- `.github/workflows/refusal-bench.yml`: runs the matrix on GitHub's machines with the `NVIDIA_API_KEY` secret and commits the results to `results/run-N` with the key scrubbed out.

Limits: the answer format offers `no_record` as a choice, which makes refusing easier than in free text. One run per cell, so small gaps are noise. The hand-written pack was written around four atta questions, so on the other 59 it is a test of whether its habits carry over.

## Follow-up conversations

`ontology/conversation.py` keeps the state of a conversation in code: what was calculated, which results are stand-ins, their limits, and what the user said (never used as a record). It can show the working again, reject a shortcut listed in `knowledge-layer/conversation-rules.json`, and check a sentence before it is published (numbers, stated basis, confidence words). No confidence level is accepted, because no rule for one has been agreed. Without a planner, only "show me how" and `can I publish "..."` are read as follow-ups; other follow-ups need a planner to propose the step. The tests (`ontology/conversation_tests.py`) use hand-written steps; a model-proposed run on 40 new turns (6 Dec 2026, `results/fresh-questions-2026-12-06/`) found 3 wrong of 40, which show where the checks end. The rules were approved in the 30 Nov 2026 review. The publishing check also flags a month the records do not fully cover, customers or shoppers where bills or debits were counted, cases called lines, and a June date on which a daily calculation shows zero. These are word checks, not a reading of the sentence.
