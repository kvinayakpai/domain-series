# What only a person can approve (Store 014 conversational layer)

**Status, 5 Dec 2026: signed off.** Vinayak Pai, named owner of the store's numbers, reviewed every item and approved it. The sign-off is in `HUMAN-REVIEW-SIGN-OFF-2026-12-05.md`; the four small fixes it asked for are applied.

Result after the sign-off: 313 benchmark replies are right or right refusals (230 answers and 83 refusals in the run), and three runs with different hash seeds give one hash (66a3f275b74916eb on the final commit of 5 Dec; the earlier figure eb88d15bbe6268b7 could not be reproduced at any commit and was corrected on 6 Dec 2026) on all 837 replies.

| Item | Decision on 5 Dec 2026 |
|---|---|
| Lost-sales estimate (Q002, Q280, Q299) and the 20 times usual-gap rule | Approved |
| Owner of the store's numbers | Vinayak Pai |
| Questions with no period | Keep answering over the full coverage and print the dates used |
| 228 stored plans (84 changed after the 30 Nov review) | All approved; one stale plan (2e1ed1eed3b57a70, superseded by L56) removed, so 227 remain and all carry a reviewer |
| 67 learned entries | All reviewed |
| 53 readings | All reviewed; R42 now says "not cases", R35 says "point to ... not to loss" |
| 121 proposed metrics | Approved as owner-confirmed; `delivery_on_time_in_full` now filters on `s.arrived_ts` (the window lookup in `semantic.py` accepts a source's other time columns) |
| Gap list (54), conversation rules | Approved |

Done after the sign-off (5 Dec 2026, evening): L48 now says what the other two OTIF options in the question mean; `write_off_rate`, `week1_to_week2_change`, `june_vs_may_sales`, `days_with_no_shipment` and `line_revenue_share_by_tender_by_day` take their dates from the days the sales records cover instead of hardcoded June dates (all other replies unchanged, byte for byte). `unrefunded_at_review` keeps its fixed 29 June 09:00 cutoff because that review time is its definition. The hash is now eb88d15bbe6268b7 (three seeds agree).

Not in this layer's scope: the LinkedIn slips are fixed on LinkedIn first, then synced to the site.
