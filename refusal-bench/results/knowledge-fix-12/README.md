# Third round: fix the 14 new errors (29 Nov 2026)

**Asked by Vinayak:** "Go ahead" (fix the 14 new errors, the 3 partly replies, keep approved plans apart from the clear).

- 14 learned entries L17 to L30 (Q053, Q102, Q103, Q210, Q287, Q214, Q215, Q224, Q228, Q231, Q144, Q154, Q202, Q209), each pointing at a general metric.
- New general metrics (96 in all): `settlement_vs_provider_successes`, `psp_bill_ref_filled`; `extra_debits_and_refunds` now lists every day asked about, with 0 days shown.
- `plan_cache.py clear` removes only plans without `reviewed_by`; `plan_cache.py review "<question>" "<name>"` records a person's approval. 0 plans are approved yet.
- Plans had to be re-stamped (`refresh`, 252 kept, 0 changed) after the logic change; a run before that is not valid.
- Three runs (hash seeds 1, 2; shuffled rows) identical (hash 1dbf1b26bd67a9b1). Two runs on records without 28 June (3,001 rows removed) identical (hash 58988c6772fa4dcc).
- 24 replies changed against the second round (17 benchmark, 7 holdout). Three blind checkers recomputed the 18 benchmark replies that matter: 14 correct, 3 correct refusals, 1 partly (Q303: premise 'and 21 June' not corrected, no conclusion drawn; weekly figures right). Q205 and Q212 are now right.
- Not done: Q303; the fresh test of rewordings; the 7 changed holdout replies are not checked by a person or checker.
