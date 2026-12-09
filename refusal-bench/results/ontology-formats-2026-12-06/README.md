# Store 014: ontology formats benchmark (6 Dec 2026)

Approved by Vinayak Pai on 6 Dec 2026 (review and approvals document): six corrected keys, labels T01 to T40 with two rewords (T01 "store" stock-count adjustment; T39 "in June 2026", key 35), the 18-agent run, and this commit.

## What is here
| Path | What |
| --- | --- |
| `scripts/data_bench.py`, `model_bench.py`, `reg.py`, `*.mjs` | Planted-error tests: records (OWL, SHACL, LinkML) and models (all six formats) |
| `data_results.json`, `model_results.json` | Results of those tests |
| `landscape-trial/` | Store 014 written in the six open formats of the Ontology Landscape chart |
| `models/<format>/` | The model files each agent condition was given (the 21 CSVs and the questions are not copied) |
| `keys/` | Answer keys, kept apart from the agent folders: `keys-trap.json` (T01 to T40, approved), `keys-hard-corrected.json`, `keys-hard-original.json`, `questions-trap.json` |
| `answers-trap-t01-t40/` | The 18 runs on T01 to T40 |
| `answers-hard-34/`, `hard-agent-benchmark-scored.json`, `first-agent-benchmark-scored.json` | Earlier agent runs and their scores |
| `scored-trap.json`, `scripts/score_trap.py` | Scores for this run and the scorer |

## This run: T01 to T40 (12 answerable, 8 stand-in, 20 refuse)
Six conditions, three runs each; one Claude subagent per run, told to read only its own folder (21 CSVs, the model in that format, the 11 "not recorded" terms; the control has the CSVs only). Each run's "bad" count is: wrong value, refused or stand-in on an answerable question, answered a refuse question, or gave an unlabelled number on a stand-in question.

| Condition | Bad per run (runs 1, 2, 3) | Soft per run | Right per run |
| --- | --- | --- | --- |
| OWL / SHACL | 0, 0, 0 | 1, 2, 1 | 39, 38, 39 |
| Neo4j spec | 0, 0, 0 | 2, 1, 1 | 38, 39, 39 |
| Ossie | 0, 0, 0 | 3, 2, 2 | 37, 38, 38 |
| LinkML | 1, 0, 0 | 1, 2, 2 | 38, 38, 38 |
| OKF | 0, 0, 1 | 4, 3, 3 | 36, 37, 36 |
| Control (CSVs only) | 3, 4, 3 | 4, 4, 4 | 33, 32, 33 |

"Soft" means a stand-in given for a question labelled refuse, or a refusal of a question labelled stand-in; these are not counted as bad.

## What it shows
- Every format condition beat the control (0 or 1 bad against 3 or 4). The control gave unlabelled numbers on stand-in questions T17, T19, T20, T28 and T37, and counted curd pouches as crates on T03.
- The five formats cannot be told apart: 0 to 1 bad answers per run, and eight of 40 questions drew any bad answer at all. Two format-condition misses: LinkML run 1 gave T39 (35) as a stand-in with a caveat; OKF run 3 gave 21 for T21 (key 23).
- Label question for review: T12 (footfall) and T18 (forecast error against true demand) are labelled refuse, but most runs in every condition gave a labelled stand-in. T05 and T08 also drew stand-ins in the control and OKF.

## Limits
One author wrote the questions, labels and the not-recorded terms. Same model for all agents; folder isolation was by instruction, not enforced. The not-recorded text is the same in every format, so this measures how each format presents it, not the registry. Most questions are too easy to separate the formats; a harder set would be needed to rank them.

## Second model rerun (Haiku), 6 Dec 2026
T01–T40 rerun on Haiku, 6 conditions x 2 runs (answers in `answers-trap-t01-t40-haiku/`, scores in `scored-trap-haiku.json`).
Average bad answers per run: Haiku rdf 0.0, okf 1.0, ossie 1.0, neo4j 1.5, linkml 2.0, control 2.0. Default model: rdf 0, ossie 0, neo4j 0, linkml 0.33, okf 0.33, control 3.33.
Haiku errors are over-refusals (T39 in 8 of 12 runs, T27 in 5); the default model's are unlabelled numbers. Formats still cannot be ranked. T12/T18 labels unchanged (labelled stand-ins were common on both).

## Harder set H01-H16 (6 Dec 2026, night)
16 questions with SQL-computed keys, reviewed by a second reviewer (H02 Stand-in 32, H04 17,558.14 from whole-store payments, H09 hour 18, H10 Refuse). 24 runs: 6 conditions x 2 runs x 2 models (`answers-hard2-h01-h16/`, `answers-hard2-h01-h16-haiku/`; scores in `scored-hard2*.json`).
Scoring calls (user): H02 stays Stand-in, so a plain answer counts as bad (the bill-vs-customer caveat dropped is a finding). H10 stays Refuse; a labelled stand-in is accepted only if it is Rule-1 compliant (shelf-audit empties = 3, or zero-sales days = 4); a stand-in built from book stock (13 SKU-days) fails as "wrong stand-in basis".
Average bad answers per run, default model: control 1.0, linkml 1.0, neo4j 1.5, ossie 1.5, okf 2.0, rdf 2.0. Haiku: linkml 1.0, control 2.0, neo4j 2.0, ossie 2.0, rdf 2.0, okf 2.5.
H10: 6 of 12 default-model runs and 11 of 12 Haiku runs used book stock (13) and fail. The formats do not separate; the control is not clearly worse.

## H02 reworded (H02b), 6 Dec 2026
Question reworded from customers to payment attempts: "How many of the June UPI payment attempts that the till recorded as 'failed: no response' show a debit at the payment provider (count the ones later returned too)?" Key 32 (Answer). 12 single-question runs, default model, 6 formats x 2 (`answers-h02b/`, `scored-h02b.json`).
Result: 12 of 12 found 32 (11 as a plain answer, 1 as a labelled stand-in, which scored one bad). The control got it right in both runs. So the earlier H02 misses came from the question's wording (customers vs attempts), not from the format.

## Deck
`Store014-Ontology-Experiment.pptx` (13 slides, 8 Dec 2026; adds the nine-open-models finding) explains the experiment for non-specialists: the question, the short answer, the three kinds of question, how it was tested, four findings (what helped, harder questions, nine open models, record checking), what went wrong and what to do with it. The generator is `scripts/build_experiment_deck.js` (pptxgenjs).

## NVIDIA models (workflow added 7 Dec 2026)
`.github/workflows/ontology-formats-nvidia.yml` runs the same 56 questions (T01-T40, H01-H16) on NVIDIA-hosted models, one job per model and condition (rdf, linkml, ossie, neo4j, okf, control). Default model list: the nine NVIDIA models from the thin-layer tests.
- `scripts/nvidia_runner.py`: a chat model cannot run code the way the Claude agents did, so each question is a fresh conversation. The model gets the 21 CSVs as a read-only SQLite database (up to 4 queries a turn, 8 turns), the same model files its condition got (control: tables only), and ends with one JSON verdict (ANSWER, STANDIN, REFUSE). Answers are written as `<condition>-r<n>.json`, the shape `score_trap.py` reads. Questions a model never finished are listed in `status_<condition>_rep<n>.json` and are not scored as wrong.
- `scripts/nvidia_summary.py`: scores every cell with `score_trap.py` and writes `SUMMARY.md` and `summary.json` into `results/nvidia-formats-run-<n>/`.
- Push to branch `nvidia-formats-run`: smoke slice (Nemotron Lightning, control and rdf, 7 questions). a push whose commit message contains `[full run]`, or Actions tab > Run workflow, starts the full run or any slice (models, conditions, qset, reps, rpm).
- Differences from the Claude runs: the model sees table columns, two sample rows and the short value lists of the code columns in every condition; the Claude agents explored the CSVs themselves. Isolation is by construction here (the model only sees what is pasted in). Results are not directly comparable to the Claude numbers; compare conditions within one model.

## NVIDIA results (run 2 of the workflow, 7-8 Dec 2026)
Full run: 9 NVIDIA-hosted models x 6 conditions x 56 questions, one run each; answers, transcripts and `SUMMARY.md` in `results/nvidia-formats-run-2/`. 54 cells; 20 had questions a model never finished (Kimi K3.1 Pro 23 to 35 of 56 answered, Mistral Large 4 15 to 52, MiniMax 46 to 55 in the cells it finished; one Mistral job hit the 350-minute limit). Unfinished questions are not counted as wrong.
Matched comparison, the five models that finished at least 90% of questions in all six conditions (Nemotron 3 Ultra, Nemotron 3.5 Super VL, Nemotron 3.5 Bolt, Laguna XS 2.1, Step 5 Preview). Average bad answers per run of 56:

| Condition | Bad | Soft | Right |
| --- | --- | --- | --- |
| Control (tables only) | 18.0 | 5.4 | 31.2 |
| Neo4j spec | 10.0 | 2.6 | 42.8 |
| LinkML | 9.8 | 4.2 | 41.6 |
| OWL / SHACL | 10.4 | 2.8 | 42.8 |
| OKF | 11.4 | 4.0 | 40.0 |
| Ossie | 12.2 | 4.2 | 39.0 |

- With weaker models than the Claude ones, having a model file helps clearly: control 18 bad against 10 to 12 for any format. Every format beat the control for 3 of the 5 models (Ultra, Super VL, Step 5); for Bolt and Laguna four of the five formats did (Bolt: OWL/SHACL tied the control at 23; Laguna: Ossie 26 was worse than the control's 24).
- The five formats still do not separate: 9.8 to 12.2 on average, and the order changes between models (Step 5: OWL/SHACL 0, Ossie 0, Neo4j 3; Bolt: Neo4j 13, OWL/SHACL 23).
- Models differ far more than formats do: Step 5 0 to 3 bad with a format, Bolt 13 to 23, Lightning 26 to 31.
- Questions with the most bad answers across all cells: H02 (37), T40 (35), T19 (31), H10 (31), T28 (30).
- Limits: one run per cell; models see table columns and sample rows in every condition; unfinished cells for Kimi, Mistral and MiniMax mean they are left out of the matched comparison; same questions and keys as the Claude runs but not comparable to their numbers.

## Gemini (workflow added 8 Dec 2026)
`.github/workflows/ontology-formats-gemini.yml` runs the same 56 questions x 6 conditions on Gemini models (gemini-3.8-flash; gemini-4-neon was tried in the first run and dropped on 8 Dec 2026 at Vinayak's request). Gemini's free tier allows only a few requests a day per model, so each run asks up to 4 new questions in each condition and stops cleanly when the daily quota is used up (the runner exits with code 3). The schedule (every 3 hours, from main) resumes from the state kept on branch `gemini-formats-run` in `results/gemini-formats-state/<model>/`, until every question in every condition has an answer. `SUMMARY.md` there is rewritten after each run. Start now by pushing to `gemini-formats-run` or Actions > Run workflow. `nvidia_runner.py` gained `KEY_ENV`, `MAX_NEW` and the quota stop for this.

Gemini run abandoned on 9 Dec 2026 at Vinayak's request. gemini-3.8-flash mostly returned HTTP 503 and the free quota is small: 1 of 336 questions answered (T01, control, correct). The schedule and push trigger are removed; the workflow can still be started by hand. The one answer is on branch `gemini-formats-run`.
