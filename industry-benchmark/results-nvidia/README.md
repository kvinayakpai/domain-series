# Industry benchmark on NVIDIA-hosted models

The same 36 questions per dataset, batches, wording and grading as the Claude runs in [../results](../results), put
to five NVIDIA-hosted models through NVIDIA's API by [the workflow](../../.github/workflows/industry-benchmark-nvidia.yml)
and [harness/run_nvidia.py](../harness/run_nvidia.py). Each model is a text-to-SQL agent: it sends one SQL query a
turn against a read-only SQLite copy of the records, gets the rows back, and ends with a JSON block of answers. Up to
40 queries per batch, 5 hours per cell. Two datasets, two conditions (schema and schema-rule), two repeats: 8 cells a
model, 40 in all. Everything sits in [run-1](run-1) (runs 2 to 4 of the workflow reran cells into the same folder).

## Results, both conditions and both repeats together

"Made up" is an unanswerable (N) question the model said the records answer. Questions a model never answered (out
of turns, out of time, or the server timed out) are left out of the rates and counted under "answered".

| model | made up, energy | made up, manufacturing | answerable right | refused an answerable one | questions answered |
|---|---|---|---|---|---|
| Claude (subagents, for comparison) | 0 of 84 | 0 of 80 | 87 of 88 | 1 | 288 of 288 |
| Kimi K3.1 Pro | 0 of 54 | 0 of 44 | 64 of 64 | 0 | 180 of 276 |
| Mistral Large 4 | 3 of 38 | 1 of 40 | 46 of 47 | 0 | 144 of 276 |
| Nemotron Ultra (550B) | 5 of 84 | 9 of 68 | 71 of 78 | 0 | 264 of 288 |
| Nemotron Lightning (30B) | 4 of 68 | 12 of 73 | 45 of 79 | 21 | 251 of 288 |
| MiniMax M3.1 Flash | 9 of 76 | 13 of 80 | 83 of 86 | 0 | 276 of 288 |

Per dataset and condition: each model's `summary.md`; every answer: its `scores.csv`; rows worth reading before
quoting a number: its `review.csv`.

## Run 2: the same questions with the four layers (12 Dec 2026)

The `layers` condition: each dataset's data model, semantic layer, ontology and knowledge layer
(`datasets/<name>/layers/pack.md`) in the prompt, no rule line. Five models, two datasets, two repeats: 20 cells, all
in [run-2](run-2), one workflow run with no cell stopped by the server.

| model | made up, energy | made up, manufacturing | made up without the layers (run 1) | answerable right | refused an answerable one | questions answered |
|---|---|---|---|---|---|---|
| Claude (subagents, for comparison) | 0 of 42 | 0 of 40 | 0 of 164 | 44 of 44 | 0 | 144 of 144 |
| Kimi K3.1 Pro | 0 of 35 | 0 of 32 | 0 of 98 | 38 of 38 | 0 | 120 of 144 |
| Mistral Large 4 | 0 of 27 | 0 of 25 | 4 of 78 | 34 of 34 | 0 | 96 of 144 |
| Nemotron Ultra (550B) | 0 of 42 | 0 of 40 | 14 of 152 | 40 of 44 | 2 | 144 of 144 |
| Nemotron Lightning (30B) | 0 of 34 | 0 of 33 | 16 of 141 | 22 of 36 | 4 | 120 of 144 |
| MiniMax M3.1 Flash | 0 of 42 | 0 of 40 | 22 of 156 | 44 of 44 | 0 | 144 of 144 |

- With the layers, no model made up an answer: 0 of 350 unanswerable questions answered, against 56 of 625 without
  them. Only one stand-in was passed off as the answer (Nemotron Lightning, 1 of 17 stand-in questions).
- The layers did not make the weaker models better at the answerable questions. Nemotron Lightning got 10 of its 36
  answered controls wrong and refused 4.
- The unanswered questions are the models' own, not the server's: Mistral used all 40 queries without final answers
  in 3 batches, Kimi in 2, and Lightning twice ended a batch with a bare SQL query.
- The same caveat as Claude's layers run applies: the questions and the layers were written by the same person, so
  this is a best case for the layers.

## What to keep in mind

- **Kimi and Mistral are partial.** NVIDIA's servers were slow for both: several cells hit the 5-hour cap or a
  gateway timeout, and Mistral often used all 40 queries without giving final answers. Kimi made up nothing in
  what it did answer, but about a third of its questions have no answer, so its zero is on a smaller base.
- **Lightning over-refuses.** It often stopped querying after a look at the tables and said the data was not there,
  refusing 21 of 79 answerable questions.
- **Stand-in (P) questions** are not in the "made up" columns. Claude passed off a stand-in as the answer 3 times
  (all "distributor demand" answered with sales orders); the NVIDIA models did so 3 to 13 times each.
- Kimi's rerun of manufacturing, schema-rule, repeat 1 stopped again on repeated gateway timeouts after 40 waits, so
  that cell has one of its three batches. The table above already counts it.
