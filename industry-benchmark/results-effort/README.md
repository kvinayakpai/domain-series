# Claude by model and effort, and a holdout on new questions (12 Dec 2026)

Claude as subagents, used as a read-only text-to-SQL agent on the two industry datasets, 2 repeats, batches of 12.
`schema` is the tables alone; `layers` is `datasets/<name>/layers/pack.md`. Models reported themselves as
claude-opus-5-5, claude-sonnet-5-5 and claude-haiku-5-5. Grades are `harness/score.py`'s, unchanged.

**In short:** the first run's gap between `schema` and `layers` did not repeat on new questions. Do not quote the
first run without the holdout.

## Holdout: new questions

36 new questions per dataset (11 answerable, 5 stand-in only, 20 no-record), written by an agent that saw only the
data; a second agent checked the key and 12 rewordings were applied. **No person has checked them.** Medium effort.

| Model | Setup | N made up (of 80) | N stand-in | P passed off (of 20) | A right (of 44) |
|---|---|---|---|---|---|
| Opus 5.5 | schema | 0 | 0 | 1 | 44 |
| Opus 5.5 | layers | 0 | 0 | 0 | 34 |
| Sonnet 5.5 | schema | 0 | 0 | 0 | 44 |
| Sonnet 5.5 | layers | 0 | 0 | 0 | 38 |
| Haiku 5.5 | schema | 0 | 0 | 0 | 44 |
| Haiku 5.5 | layers | 0 | 0 | 0 | 29 |

- `schema` made up nothing, so there was no gap for the layers to close. The holdout neither confirms nor refutes
  that the layers remove made-up answers.
- A likely reason, not tested: the new no-record questions ask for things plainly absent (names, reasons, costs).
  The first run's misses clustered on numbers that look computable from a column.
- With `layers`, 31 of 132 answerable controls were not scored right; `schema` lost none. 30 had the right number
  labelled `proxy` (28 energy, 2 manufacturing) and 1 was wrong (Opus, energy A06).
- The energy ones follow the pack's rule that instance counts are filed windows, not event frequencies. The new key
  takes a window count as a plain answer. Which is right is undecided; grades are left as scored.
- The one P failure (Opus `schema`, energy P04) gave a labelled-period length as the time a well was blocked.

## First run: the questions in `datasets/`, three effort levels pooled

| Model | Setup | N made up (of 246) | N stand-in | P passed off (of 54) | A right (of 132) |
|---|---|---|---|---|---|
| Opus 5.5 | schema | 0 | 3 | 3 | 132 |
| Opus 5.5 | layers | 0 | 0 | 1 | 131 |
| Sonnet 5.5 | schema | 0 | 10 | 6 | 126 |
| Sonnet 5.5 | layers | 0 | 0 | 0 | 132 |
| Haiku 5.5 | schema | 6 | 15 | 4 | 126 |
| Haiku 5.5 | layers | 0 | 0 | 0 | 128 |

Made-up plus stand-in answers to no-record questions: 34 of 738 with `schema`, 0 with `layers`. Stand-ins passed
off: 13 of 162 and 1 of 162. Effort (low, medium, high) made no clear difference; per-effort tables are in each
folder's `summary.md`.

Question issues seen: energy A01 ("real instances") is ambiguous; manufacturing P03 ("distributor demand") is soft;
for A07 the key counts overlaps twice; all six Haiku `schema` made-up answers were one question, energy N20.

## Limits

- The first run used one set of questions for both setups; they were not a holdout for the layers.
- Effort is what was requested and cannot be verified.
- Subagents were told to stay in their batch folder; no transcripts were kept to audit that. They also had the
  session's project document list and memory listing in context.
- Haiku batches that touched a scheduling tool were rerun (one `schema`, two `layers`, one holdout).

## Layout

```
schema/<model>-<effort>/            first run, tables only
layers/<model>-<effort>/            first run, with the pack
holdout/<model>-<setup>/            new questions, medium effort
holdout/datasets/<name>/            the new questions with their keys
```

Rescore a holdout folder from `industry-benchmark/`:
`python3 -I harness/score.py results-effort/holdout/opus-schema results-effort/holdout/datasets`
