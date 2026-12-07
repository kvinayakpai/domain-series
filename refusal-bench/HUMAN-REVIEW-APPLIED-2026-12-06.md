# Store 014: human review of 6 Dec 2026, applied

Owner: Vinayak Pai. This note says what was applied from the review of the fresh-question run (`results/fresh-questions-2026-12-06/`), what was already on main, and what is not done. The oil-and-gas data and the LinkedIn mirror files were not touched.

## Already on main from the 5 Dec sign-off (checked, not redone)
`R35` and `R42` wording, `delivery_on_time_in_full` on `s.arrived_ts`, the stale plan `2e1ed1eed3b57a70` removed, every learned entry and reading marked `reply_reviewed_by_a_person: true`, owner Vinayak Pai.

Not added: the sentence on `L48` that 92% is 23 of 25 and 84% is 21 of 25. `L48` already says what the two other options mean, but 21 of 25 is not computed by any metric and a reading may only hold numbers its reply prints. It needs a metric first.

## New metrics (9)
`write_offs_at_cost`, `upi_failure_rate_by_hour`, `units_by_weekday`, `upi_success_by_day`, `pallet_weight_check` (the five asked for), and four small ones the questions needed: `store_orders_by_reason` (W23), `charged_twice_refunded_within_days` (P34, both clocks: 16 of 23 = 69.6% from the complaint, 1 of 23 = 4.3% from the debit), `units_by_date_with_weekday` (W35: Sundays 366, 365, 453, 611) and `cases_ordered_vs_received_by_sku` (W40: matched on order and item, so the May order received on 1 June is shown apart).

## Widened
`refund_wait_debit` takes `window`; `forecast_wmape` takes `product` and `window`; `upi_success_provider` takes `window` and `exclude_dates` (96.13% without 20 June). The planner's date checks accept a month-end day list when at least one day is inside the records (29 and 30 June), and do not require the day named after before/after/excluding to be inside the filtered dates.

## Questions routed (35 knowledge-layer entries, L68 to L102)
Each answers from existing metrics, says what the records do not hold, and carries a reading whose numbers are printed in its reply. Customers are never named: bills and provider references are the handle. P41 says 3 extra debits worth 2064.2 rupees were never refunded; M12 says the review time is 29 June 09:00.

## Conversation layer
`show me how` after an unanswered turn now says so and shows the last answered working (C01-3). OTIF per delivery, per line and on-time together carry the explanation of why they differ (C04-2). Pallet weight against the notice, and the 22 June delivery follow-ups, are routed to `notice_lines_vs_dc_corrections` and `stock_corrections_by_row` (C04-4, C05-2, C05-3, C05-4). "How sure" gets "no confidence score is assigned" (C05-3). The 6 Dec fixes for C08-1 and C10-4 are intact.

**C08-2 and C10-3 re-checked (6 Dec, evening).** C10-3 ("which customers had no refund yet by 28 june") now answers: 4 extra debits worth 2,846.06 rupees unrefunded at the 29 June review (3 never refunded, 1 refunded on 29 June), listed by bill and rrn, and says no table identifies a customer. C08-2 ("what about only the week of 15 june") was only partly fixed and is now fixed in code: (1) `forecast_vs_sales` is registered in `conversation-rules.json` as "net forecast bias against recorded sales (not accuracy)", a stand-in for forecast accuracy against demand, so it carries the label alone and on follow-ups; (2) a new reroute `forecast-accuracy-follow-up` adds `forecast_wmape` beside `forecast_vs_sales` with the same product and dates when the conversation asked about accuracy (week of 15 June, atta 5 kg: WMAPE 31.2%, checked against the CSVs: 160.83 forecast, 172 sold, net bias -6.5%); (3) a follow-up that reruns metrics of the last answered step with new settings keeps their stand-in labels. Six new tests in `conversation_tests.py`.

## Plans
29 plans stored from the two-planner run and approved by Vinayak: 23 Opus, 5 Sonnet, and W26. 256 stored plans, all reviewed, all giving their accepted answer.

## Checks
`planner_tests`, `conversation_tests`, `thin_layer_tests`, `plan_cache_tests`, `readings_check` and `run_metrics` pass. The 837 benchmark replies give one hash on three seeds: `e59ca1b0e4eff73e` (was `66a3f275b74916eb`). Only four replies changed, all by one added line (`Settings: no dates named ...`) because `refund_wait_debit` now declares a window; no answer, decision or source changed. The 40 conversation turns replay to the same output twice.

## Not done, needs a decision
Guards are relaxed per question (an exact-wording knowledge-layer entry), not as a general rule: a reworded version of M11, M12 and the others still goes to the planner path. The published posts, decks and `src/data/store014-layer.json` still quote the old hash `66a3f275b74916eb`; they are outside this pass.
