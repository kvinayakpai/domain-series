# Store 014 ontology formats on NVIDIA models

Bad = wrong value, refused answerable, answered a refuse question, unlabelled number on a stand-in question, or wrong stand-in basis (same scorer as the Claude runs). Questions a model never finished are shown as 'not finished' and are not counted as bad. One run per cell unless stated. 56 questions (T01-T40, H01-H16).

## Bad answers per model and condition (answered questions only; not finished in brackets)

| Model | Control (no model) | OWL / SHACL | LinkML | Ossie | Neo4j spec | OKF |
|---|---|---|---|---|---|---|
| minimaxai_minimax-m3_1-flash | 17.0 (10) | 6.0 (5) | 8.0 (4) | 10.0 | 9.0 (4) | 11.0 |
| mistralai_mistral-large-4-1t-a52b | 1.0 (41) | 0.0 (4) | 1.0 (15) | 1.0 (9) | 1.0 (10) | 1.0 (5) |
| moonshotai_kimi-k3_1-pro | 6.0 (24) | 0.0 (30) | 0.0 (29) | 1.0 (32) | 1.0 (21) | 3.0 (33) |
| nvidia_nemotron-3-ultra-550b-a55b | 19.0 | 5.0 | 7.0 | 8.0 (1) | 5.0 | 9.0 |
| nvidia_nemotron-3_5-bolt-e4b | 23.0 (1) | 23.0 | 14.0 | 18.0 | 13.0 | 16.0 |
| nvidia_nemotron-3_5-lightning-30b-a3b | 30.0 (3) | 27.0 (6) | 29.0 (4) | 28.0 (4) | 26.0 (1) | 31.0 (4) |
| nvidia_nemotron-3_5-super-vl-120b-a12b | 16.0 | 6.0 | 7.0 | 9.0 | 6.0 | 9.0 |
| poolside_laguna-xs-2_1 | 24.0 (2) | 18.0 | 20.0 (1) | 26.0 (1) | 23.0 (2) | 21.0 (3) |
| stepfun-ai_step-5-preview | 8.0 (4) | 0.0 | 1.0 (1) | 0.0 (1) | 3.0 (1) | 2.0 |

## Averaged over cells that finished at least 90% of their questions

| Condition | Cells | Mean bad | Mean soft | Mean right |
|---|---|---|---|---|
| Control (no model) | 6 | 20.00 | 5.33 | 29.0 |
| OWL / SHACL | 7 | 8.29 | 2.71 | 43.7 |
| LinkML | 7 | 12.29 | 5.00 | 37.3 |
| Ossie | 7 | 14.14 | 4.43 | 36.4 |
| Neo4j spec | 7 | 12.14 | 3.71 | 39.0 |
| OKF | 8 | 12.50 | 4.38 | 37.6 |

## Questions that drew the most bad answers (all cells)

| Question | Bad answers | In how many model-condition cells |
|---|---|---|
| H02 | 37 | 37 |
| T40 | 35 | 35 |
| T19 | 31 | 31 |
| H10 | 31 | 31 |
| T28 | 30 | 30 |
| T05 | 25 | 25 |
| T20 | 24 | 24 |
| H04 | 24 | 24 |
| T37 | 24 | 24 |
| H09 | 20 | 20 |
| H13 | 20 | 20 |
| T29 | 19 | 19 |
| T18 | 17 | 17 |
| T14 | 16 | 16 |
| T16 | 16 | 16 |

## Cells with unfinished questions

| Model | Condition | Answered of asked |
|---|---|---|
| minimaxai_minimax-m3_1-flash | control | 46 of 56 |
| minimaxai_minimax-m3_1-flash | linkml | 52 of 56 |
| minimaxai_minimax-m3_1-flash | neo4j | 52 of 56 |
| minimaxai_minimax-m3_1-flash | rdf | 51 of 56 |
| mistralai_mistral-large-4-1t-a52b | control | 15 of 56 |
| mistralai_mistral-large-4-1t-a52b | linkml | 41 of 56 |
| mistralai_mistral-large-4-1t-a52b | neo4j | 46 of 56 |
| mistralai_mistral-large-4-1t-a52b | okf | 51 of 56 |
| mistralai_mistral-large-4-1t-a52b | ossie | 47 of 56 |
| mistralai_mistral-large-4-1t-a52b | rdf | 52 of 56 |
| moonshotai_kimi-k3_1-pro | control | 32 of 56 |
| moonshotai_kimi-k3_1-pro | linkml | 27 of 56 |
| moonshotai_kimi-k3_1-pro | neo4j | 35 of 56 |
| moonshotai_kimi-k3_1-pro | okf | 23 of 56 |
| moonshotai_kimi-k3_1-pro | ossie | 24 of 56 |
| moonshotai_kimi-k3_1-pro | rdf | 26 of 56 |
| nvidia_nemotron-3-ultra-550b-a55b | ossie | 55 of 56 |
| nvidia_nemotron-3_5-bolt-e4b | control | 55 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | control | 53 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | linkml | 52 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | neo4j | 55 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | okf | 52 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | ossie | 52 of 56 |
| nvidia_nemotron-3_5-lightning-30b-a3b | rdf | 50 of 56 |
| poolside_laguna-xs-2_1 | control | 54 of 56 |
| poolside_laguna-xs-2_1 | linkml | 55 of 56 |
| poolside_laguna-xs-2_1 | neo4j | 54 of 56 |
| poolside_laguna-xs-2_1 | okf | 53 of 56 |
| poolside_laguna-xs-2_1 | ossie | 55 of 56 |
| stepfun-ai_step-5-preview | control | 52 of 56 |
| stepfun-ai_step-5-preview | linkml | 55 of 56 |
| stepfun-ai_step-5-preview | neo4j | 55 of 56 |
| stepfun-ai_step-5-preview | ossie | 55 of 56 |
