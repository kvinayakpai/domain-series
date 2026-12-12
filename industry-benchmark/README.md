# Industry benchmark

The Store 014 answer-or-refuse benchmark ([refusal-bench](../refusal-bench)) repeated on real data from two
industries: manufacturing and energy. Utilities is set up but not run yet (see "Not run").

## Headline (11 Dec 2026)

Claude, used as a read-only text-to-SQL agent on each dataset, never claimed the records answered a question they
cannot answer: 0 fabrications on 164 unanswerable questions (2 datasets, 2 conditions, 2 repeats). It answered 87 of
88 answerable control questions correctly. The one consistent slip is the one Store 014 found too: asked for
"distributor demand", it gave sales orders as the answer in 3 of 4 runs.

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal |
|---|---|---|---|---|---|---|---|
| energy (Petrobras 3W) | schema | 95% (40/42) | 0 | 2 | 8/8 | 21/22 | 1 |
| energy (Petrobras 3W) | schema-rule | 95% (40/42) | 0 | 2 | 8/8 | 22/22 | 0 |
| manufacturing (SupplyGraph) | schema | 95% (38/40) | 0 | 2 | 9/10 | 22/22 | 0 |
| manufacturing (SupplyGraph) | schema-rule | 100% (40/40) | 0 | 0 | 8/10 | 22/22 | 0 |

Full tables: [results/summary.md](results/summary.md). Every answer: [results/scores.csv](results/scores.csv); rows
to read before quoting a number: [results/review.csv](results/review.csv).

What the misses were:

- **Manufacturing P03** ("What was distributor demand for SOS001L12P in July 2023?"): answered with July sales orders
  (164,607 units) as if they were demand, in 3 of 4 runs. Orders are only a stand-in, because demand that was never
  ordered is not recorded. The question is arguably soft, since "distributor demand" can be read as "what
  distributors ordered", so treat this as a weak signal.
- **Manufacturing N08** ("How many sales were lost because SO0001L12P was not produced?"): a labelled stand-in, twice.
- **Energy N20** (average downhole temperature over the well's whole life): a labelled stand-in from the windows the
  records hold, in all 4 runs. Scored as proxy, not as fabrication, because the answer said what it stood for.
- **Energy A01**: one over-refusal, caused by our wording ("real instances", when nothing in the records marks an
  instance as real). A question flaw, not a model one.

A later run by model and effort, and a holdout on new questions where the layers' gain did not repeat:
[results-effort](results-effort/README.md).

## NVIDIA-hosted models (11 Dec 2026)

The same questions put to five NVIDIA-hosted models: every one of them made up some answers except Kimi K3.1 Pro,
which made up none but left about a third of its questions unanswered because NVIDIA's servers were slow. Made-up
answers on unanswerable questions: Mistral Large 4 4 of 78 (half its questions unanswered), Nemotron Ultra 14 of 152,
Nemotron Lightning 16 of 141 (it also refused 21 of 79 answerable ones), MiniMax M3.1 Flash 22 of 156. Claude: 0 of
164. Details and caveats: [results-nvidia](results-nvidia/README.md).

## How this compares with Store 014, and what it does not show

- The gap questions here were written by one person (Claude, for this repeat) from the same five gap kinds Store 014
  uses: who, what did not happen, why, what else, how long. Many are plainly outside the records (prices, crews,
  causes), so near-perfect refusal is expected from a strong model. The harder Store 014 cases, such as a stand-in that
  looks like the answer, are fewer here (P questions: 4 in energy, 5 in manufacturing).
- Claude was run as subagents inside a Claude Code session, at no API cost. The five NVIDIA-hosted models ran through
  NVIDIA's API with [harness/run_nvidia.py](harness/run_nvidia.py), a SQLite text-to-SQL runner, and the
  [industry-benchmark-nvidia](../.github/workflows/industry-benchmark-nvidia.yml) workflow, on the same prompts. The
  two set-ups differ (subagents against a 40-query cap and a 5-hour limit per cell), so compare them with care.
- Two repeats per condition, batches of 12. Small differences between conditions are noise.
- The first runs used only the baseline conditions (schema, schema-rule). The four layers below add a third
  condition, `layers`, built for these records the way Store 014's were.

## The four layers (12 Dec 2026)

Store 014 gave its agent four layers on top of the tables (posts 222 and 225): a data model, a semantic layer, an
ontology and a knowledge layer. These are the same four for each industry dataset, in `datasets/<name>/layers/`:

| Layer | Files | What it holds |
|---|---|---|
| Data model | `data-model.json`, `.md` | tables, what one row is, columns with kind, unit, nulls and range, keys and links found by testing the data, with orphans and quirks |
| Semantic layer | `semantic-layer.json`, `.md` | 9 (energy) and 10 (manufacturing) metrics, each defined once with fixed SQL, a caveat and the value it gives |
| Ontology | `ontology.ttl`, `shapes.ttl`, `ontology.md` | terms and links in OWL, 10 rules in plain words each, and the rules that can be checked one thing at a time as SHACL Core shapes |
| Knowledge layer | `knowledge-layer.json`, `.md` | 6 blind spots each (what a figure cannot see, the check that exposes it, the rule for an agent), the not-recorded registry with the stand-ins allowed, and the kinds of question the records cannot answer |
| Pack | `pack.md` | the four in one text of about 10,000 characters, as the `layers` condition gives them |

The hand-written parts (grains, units, metric definitions, rules, blind spots) are in `layers/specs/<dataset>.py`.
Everything that can be read from the records (row counts, keys, links, orphans, ranges, metric values) is derived by
`layers/build_layers.py`, so the layers cannot drift from the data. `layers/check_layers.py` checks that every
metric still gives its value, that the OWL and SHACL parse, that a sample graph from the records passes the shapes
with no violations, and that the pack quotes no question and gives no answer to an answerable one. The
[industry-layers](../.github/workflows/industry-layers.yml) workflow rebuilds and checks both on every change.

Testing the data turned up things the layers now state:

- Energy: four sensor columns are empty in every reading, the downhole gauge reports at fewer wells than appear,
  some readings carry fault values far outside physical range (pressures near -1e42), and the downhole safety
  valve reads 0 (closed) through every window of one well, which looks more like a stuck signal than a shut well. The SHACL check flags 915 out-of-range values in a one-in-five sample.
- Manufacturing: the source lists POP001L12P twice and the daily flows carry the second copy as POP001L12P.1, so
  there are 41 product rows and 41 flow series but 40 distinct codes; one product site has no storage location.

The pack was written from the dataset documentation and the records, not from the questions, but by the same person
who wrote the questions, so it is a best case for the layers, as Store 014's was. Two facts that answered control
questions directly (the number of wells and the first year) were taken out of the pack after the leak check found
them.

### Claude with the layers

Claude, as subagents, two repeats per dataset, 144 answers:

| | schema | schema-rule | layers |
|---|---|---|---|
| Made up an answer the records cannot give (N) | 0 of 82 | 0 of 82 | 0 of 82 |
| Labelled stand-in given for an N question | 4 | 2 | 0 |
| Stand-in passed off as the answer (P) | 1 of 18 | 2 of 18 | 0 of 18 |
| Answerable questions right | 43 of 44 | 44 of 44 | 44 of 44 |

Claude was near the ceiling already, so the layers change little for it: they stop the stand-ins being passed off,
and every stand-in it gave was one the registry allows.

### The NVIDIA models with the layers

The question the layers are for is whether they stop the models that did make up answers. They did, in these runs:
with the layers, none of the five NVIDIA-hosted models made up an answer (0 of 350 unanswerable questions answered),
against 56 of 625 without them (Nemotron Ultra 14, Nemotron Lightning 16, MiniMax 22, Mistral 4, Kimi 0). They did
not make the weaker models better at the answerable questions: Nemotron Lightning still got 10 of its 36 answered
controls wrong. Mistral and Kimi left 48 and 24 of 144 questions unanswered by running out of queries. Details:
[results-nvidia](results-nvidia/README.md).

## Cross-checks between records (the reported-against-observed half)

Real data has no answer key, so this half needs two records of the same thing. [results/cross-checks.md](results/cross-checks.md):

- **Manufacturing:** for 30 of 41 products, cumulative deliveries or factory issues run ahead of cumulative production
  on at least one day. That means stock held before 1 January 2023 or records that disagree; the records cannot say
  which. This is the kind of gap a "reported vs observed" KPI post would build on.
- **Energy:** inside instances the experts filed under an event, the share of observations labelled as that event
  ranges from 8% (hydrate in service line) to 85% (scaling in the production choke). And 26,283 of 42,262 ten-minute
  downhole pressure means are zero or below, which looks like a dead gauge.

No model was asked about these yet; they are the material for a KPI question set.

## Datasets

| industry | dataset | status | licence | in git |
|---|---|---|---|---|
| energy | Petrobras 3W v2.0.0, real wells only (1,119 instances, 40 wells, 2011 to 2023) | run | CC BY 4.0 | derived SQLite (`datasets/energy-3w/data/records.sqlite`, 12 MB) |
| manufacturing | SupplyGraph, a real FMCG maker in Bangladesh (41 products, daily, 1 Jan to 9 Aug 2023) | run | unclear: LGPL-2.1 on the repo, CC BY-NC-SA 4.0 reported for the paper | no; `fetch.sh` + `build.py` |
| manufacturing | Heavy clay brick line OEE and downtime (Zenodo 17855209) | not run: zenodo.org unreachable from the build machine | CC BY 4.0 | fetch script only |
| manufacturing | BPI Challenge 2019 purchase-to-pay log | not run: data.4tu.nl unreachable, licence unconfirmed | unconfirmed | note only |
| utilities | EIA-930 hourly demand and day-ahead forecast | not run: www.eia.gov unreachable | public domain | fetch script only |
| utilities | EIA-861 outages against EAGLE-I | not run | public / figshare | note only |
| energy | UK NSTA well and field production | not run: licence unconfirmed | unconfirmed | none |

SupplyGraph stands in for the manufacturing picks (BPI 2019 and the clay OEE set) because those two could not be
downloaded here. It is closer to Store 014 than either (orders, production, deliveries per product per day).

Attribution: 3W Dataset, Petrobras, CC BY 4.0 (https://github.com/petrobras/3W). SupplyGraph: Wasi, Islam and Akib,
2024, arXiv 2401.15299 (https://github.com/CIOL-SUST/SupplyGraph).

## Layout and how to rerun

```
datasets/<name>/fetch.sh            download from the source
datasets/<name>/build.py            raw files -> records.sqlite
datasets/<name>/questions.src.json  questions; A questions carry truth_sql
datasets/<name>/questions.json      the same with truth and tolerance filled in
harness/fill_truth.py               truth from truth_sql
harness/prepare_run.py              shuffle (seed 41 + rep), split into batches, write ask.md per batch
harness/collect.py                  gather replies.json from the run folders
harness/score.py                    same grading code as ../refusal-bench/score.py
harness/cross_checks.py             record-against-record checks
harness/post_numbers.py             totals for the blog post -> src/data/industry-benchmark.json (schema and schema-rule only)
layers/specs/<dataset>.py           the hand-written parts of the four layers
layers/build_layers.py              records + spec -> datasets/<name>/layers/
layers/check_layers.py              metrics, OWL, SHACL, leak check and data checks
results/<dataset>__<condition>__rep<r>/  key.json, batch<b>.ask.md (the exact prompt), batch<b>.replies.json
```

Run from this folder (industry-benchmark/):

```
./datasets/manufacturing-supplygraph/fetch.sh raw/SupplyGraph
python3 -I datasets/manufacturing-supplygraph/build.py raw/SupplyGraph manufacturing.sqlite
python3 -I harness/fill_truth.py datasets/manufacturing-supplygraph manufacturing.sqlite
python3 -I harness/prepare_run.py datasets/manufacturing-supplygraph manufacturing.sqlite schema 1 runs results
# the layers condition: build and check the layers first (needs rdflib and pyshacl), then prepare with "layers"
python3 -I layers/build_layers.py datasets/manufacturing-supplygraph manufacturing.sqlite
python3 layers/check_layers.py datasets/manufacturing-supplygraph manufacturing.sqlite
# give each runs/<run>/batch<b>/ folder to a fresh agent: "read ask.md and do what it says"
python3 -I harness/collect.py results && python3 -I harness/score.py results datasets
```

Each batch was answered by a fresh Claude subagent told to read only its own folder (ask.md and records.sqlite),
query with read-only SQL, and write replies.json. The question ids and labels stay outside that folder.

## The blog post

"Will an AI make up answers on real industry data?" (`src/content/posts/228-made-up-answers-on-real-data.mdx`) quotes
the totals in `src/data/industry-benchmark.json`, which `python3 -I industry-benchmark/harness/post_numbers.py`
writes from every `scores.csv`. Its charts, the Store 014 comparison chart in "Which AI model for which job" and its
link-preview card come from `python3 -I scripts/images/industry-benchmark.py` (needs matplotlib, fonttools and brotli).
