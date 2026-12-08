# Store 014 ontology formats on NVIDIA models

Bad = wrong value, refused answerable, answered a refuse question, unlabelled number on a stand-in question, or wrong stand-in basis (same scorer as the Claude runs). Questions a model never finished are shown as 'not finished' and are not counted as bad. One run per cell unless stated. 56 questions (T01-T40, H01-H16).

## Bad answers per model and condition (answered questions only; not finished in brackets)

| Model | Control (no model) | OWL / SHACL | LinkML | Ossie | Neo4j spec | OKF |
|---|---|---|---|---|---|---|
| gemini-3_8-flash | 0.0 (55) | - | - | - | - | - |

## Averaged over cells that finished at least 90% of their questions

| Condition | Cells | Mean bad | Mean soft | Mean right |
|---|---|---|---|---|

## Questions that drew the most bad answers (all cells)

| Question | Bad answers | In how many model-condition cells |
|---|---|---|

## Cells with unfinished questions

| Model | Condition | Answered of asked |
|---|---|---|
| gemini-3_8-flash | control | 1 of 56 |
