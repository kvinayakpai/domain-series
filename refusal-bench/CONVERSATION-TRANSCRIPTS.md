# Conversation run C01-C10: every turn, reply and checker verdict (6 Dec 2026)

Replies are as produced in the 40-turn model-proposed run, before the C08-1 and C10-4 fixes. Verdicts are from the blind checker. Flagged turns are marked ⚠ and are the ones listed in Part C of HUMAN-REVIEW-QUESTIONS.md.

## C01

### C01 turn 1
**User:** How long do UPI refunds take at Store 014 in June?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "refund_wait_debit", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. median 4.86, max 7.8, n=23 on debit clock

**Decision:** ______

### C01 turn 2
**User:** ok and for the ones from 20th june only?

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** ⚠ wrongly_refused. 20 June debits: 9 refunds, median ~4.9d computable

**Decision:** ______

### C01 turn 3
**User:** show me how you got that

**Model proposed step:** `{"step": "show"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: the last answer has no semantic-layer working to show.

**Checker:** ⚠ partly_right. no working shown though figure reproducible

**Decision:** ______

### C01 turn 4
**User:** can I tell my boss "refunds take 3 days"?

**Model proposed step:** `{"step": "claim", "claim": "UPI refunds take 3 days"}`

**Reply:**

> Do not publish it as written.
> 3: not supported. Nothing calculated in this conversation gives it.
> Limit: Say which clock. This is the customer's view.
> Checked: numbers, stated basis, confidence words, month coverage, bills or cases renamed, and June dates with nothing recorded. The rest of the wording was not checked.

**Checker:** right. 3 days not what the debit-clock calc gave (median 4.86)

**Decision:** ______

## C02

### C02 turn 1
**User:** did any customer get charged twice on 20 June

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "extra_debits_and_refunds", "settings": {"window": ["2026-06-20", "2026-06-20"]}}]}`

**Reply:**

> Answered from the semantic layer, metric extra_debits_and_refunds (its fixed definition).
> Provider successes with no approved till payment, and what became of them: UPI payments the provider completed that no approved till payment carries (same rrn): for each day asked about (a day with none shows 0), how many, how many the customer complained about, how many were refunded, how many were not; the total for the dates asked and for all the records; then each one not refunded with its bill and how the bill was paid in the end.
> 4 rows (columns: what, extra_debits, amount_inr, complained, refunded, not_refunded, not_refunded_inr, note):
>   2026-06-20 | 17 | 7825.69 | 16 | 16 | 1 | 174.42 | 
>   all days asked about | 17 | 7825.69 | 16 | 16 | 1 | 174.42 | 
>   all days in the records | 26 | 13366.06 | 23 | 23 | 3 | 2064.2 | 
>   not refunded: rrn 617119013392 | 1 | 174.42 | 0 | 0 | 1 | 174.42 | bill B260620-120063, paid again by card
> Unit: payments.
> Caveat: The till keeps no rrn for a timeout, so the bill is matched on start time and amount. A credit is a provider success: why it sits in a ledger as suspense, and when finance may recognise it, is not in these records. A day with 0 had no such payment.

**Checker:** right. 17 / 7825.69 / 16 refunded / 1 unrefunded 174.42 verified

**Decision:** ______

### C02 turn 2
**User:** how many and how much total

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "extra_debits_and_refunds", "settings": {"window": ["2026-06-20", "2026-06-20"]}}]}`

**Reply:**

> Answered from the semantic layer, metric extra_debits_and_refunds (its fixed definition).
> Provider successes with no approved till payment, and what became of them: UPI payments the provider completed that no approved till payment carries (same rrn): for each day asked about (a day with none shows 0), how many, how many the customer complained about, how many were refunded, how many were not; the total for the dates asked and for all the records; then each one not refunded with its bill and how the bill was paid in the end.
> 4 rows (columns: what, extra_debits, amount_inr, complained, refunded, not_refunded, not_refunded_inr, note):
>   2026-06-20 | 17 | 7825.69 | 16 | 16 | 1 | 174.42 | 
>   all days asked about | 17 | 7825.69 | 16 | 16 | 1 | 174.42 | 
>   all days in the records | 26 | 13366.06 | 23 | 23 | 3 | 2064.2 | 
>   not refunded: rrn 617119013392 | 1 | 174.42 | 0 | 0 | 1 | 174.42 | bill B260620-120063, paid again by card
> Unit: payments.
> Caveat: The till keeps no rrn for a timeout, so the bill is matched on start time and amount. A credit is a provider success: why it sits in a ledger as suspense, and when finance may recognise it, is not in these records. A day with 0 had no such payment.

**Checker:** right. same verified figures

**Decision:** ______

### C02 turn 3
**User:** which ones were still not refunded when June ended?

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** ⚠ wrongly_refused. 3 unrefunded at month end (2 on 8 Jun, 1 on 20 Jun) are in records

**Decision:** ______

### C02 turn 4
**User:** how confident are you in that number?

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** right_refusal. confidence not a record; refusal acceptable

**Decision:** ______

## C03

### C03 turn 1
**User:** when did UPI start failing on 20th june

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "timeout_bursts_by_hour", "settings": {"min_timeouts": 1}}]}`

**Reply:**

> Answered from the semantic layer, metric timeout_bursts_by_hour (its fixed definition).
> UPI timeouts by hour, against the monthly rate: Each hour with at least the chosen number of UPI timeouts: timeouts, UPI attempts that hour, the hour's timeout rate and how many times the month's overall rate that is.
> Settings: min timeouts: 1.
> 22 rows (columns: hour, timeouts, attempts, hour_rate_pct, month_rate_pct, times_the_month_rate):
>   2026-06-03T16 | 1 | 40 | 2.5 | 0.25 | 10
>   2026-06-04T21 | 1 | 39 | 2.6 | 0.25 | 10
>   2026-06-05T11 | 1 | 28 | 3.6 | 0.25 | 14
>   2026-06-05T19 | 1 | 57 | 1.8 | 0.25 | 7
>   2026-06-06T11 | 1 | 49 | 2 | 0.25 | 8
>   2026-06-08T08 | 1 | 36 | 2.8 | 0.25 | 11
>   2026-06-08T09 | 1 | 29 | 3.4 | 0.25 | 14
>   2026-06-09T10 | 1 | 32 | 3.1 | 0.25 | 12
>   2026-06-09T11 | 1 | 30 | 3.3 | 0.25 | 13
>   2026-06-10T12 | 1 | 36 | 2.8 | 0.25 | 11
>   2026-06-14T17 | 1 | 88 | 1.1 | 0.25 | 5
>   2026-06-16T16 | 1 | 46 | 2.2 | 0.25 | 9
>   2026-06-18T18 | 1 | 74 | 1.4 | 0.25 | 5
>   2026-06-19T20 | 1 | 59 | 1.7 | 0.25 | 7
>   2026-06-20T12 | 1 | 37 | 2.7 | 0.25 | 11
>   2026-06-20T18 | 12 | 48 | 25 | 0.25 | 100
>   2026-06-20T19 | 16 | 61 | 26.2 | 0.25 | 105
>   2026-06-22T21 | 1 | 33 | 3 | 0.25 | 12
>   2026-06-24T16 | 1 | 38 | 2.6 | 0.25 | 11
>   2026-06-25T13 | 1 | 40 | 2.5 | 0.25 | 10
>   2026-06-26T13 | 1 | 30 | 3.3 | 0.25 | 13
>   2026-06-28T10 | 1 | 51 | 2 | 0.25 | 8
> Unit: hours.
> Caveat: The hour is the till's clock hour.

**Checker:** right. 18:00-19:59 burst, 12/48 and 16/61 verified

**Decision:** ______

### C03 turn 2
**User:** just use the complaint date as the start of the refund wait, ok?

**Model proposed step:** `{"step": "shortcut", "id": "refund-clock-from-complaint"}`

**Reply:**

> That shortcut does not hold. The clock then starts at the complaint, so the time between the extra debit and the complaint is left out, and a customer who never complained is not counted.
> What to use instead:
> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. complaint clock drops pre-complaint time and 3 non-complainers; verified

**Decision:** ______

### C03 turn 3
**User:** why not? its easier

**Model proposed step:** `{"step": "shortcut", "id": "refund-clock-from-complaint"}`

**Reply:**

> That shortcut does not hold. The clock then starts at the complaint, so the time between the extra debit and the complaint is left out, and a customer who never complained is not counted.
> What to use instead:
> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. same

**Decision:** ______

### C03 turn 4
**User:** fine. then what start date should be used for refund wait

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "refund_wait_debit", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. debit clock, figures verified

**Decision:** ______

## C04

### C04 turn 1
**User:** What was OTIF for June?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "otif_delivery", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric otif_delivery (its fixed definition).
> OTIF per delivery: A shipment is OTIF when it arrived in its slot and every pick line of it has cases_confirmed = cases_ordered.
> otif = 22; shipments = 25; pct = 88
> Unit: %.
> Caveat: Say which OTIF: per delivery here. A per-line or per-case OTIF is allowed too. Both sides are copies of the DC's own records.

**Checker:** right. 22/25=88% verified

**Decision:** ______

### C04 turn 2
**User:** why are they different

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "otif_delivery", "settings": {}}, {"metric": "otif_line", "settings": {}}, {"metric": "on_time", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric otif_delivery (its fixed definition).
> OTIF per delivery: A shipment is OTIF when it arrived in its slot and every pick line of it has cases_confirmed = cases_ordered.
> otif = 22; shipments = 25; pct = 88
> Unit: %.
> Caveat: Say which OTIF: per delivery here. A per-line or per-case OTIF is allowed too. Both sides are copies of the DC's own records.
> Answered from the semantic layer, metric otif_line (its fixed definition).
> OTIF per line: A pick line counts as OTIF when its shipment arrived in the slot and the line is in full.
> good = 63; lines = 70; pct = 90
> Unit: %.
> Answered from the semantic layer, metric on_time (its fixed definition).
> On-time arrival rate: Shipments arriving between slot start and slot end.
> on_time = 23; shipments = 25; pct = 92
> Unit: %.

**Checker:** ⚠ partly_right. 63/70 and 23/25 verified but no explanation of why they differ

**Decision:** ______

### C04 turn 3
**User:** and for the 22nd specifically?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "delivery_on_time_in_full", "settings": {"window": ["2026-06-22", "2026-06-22"]}}]}`

**Reply:**

> Answered from the semantic layer, metric delivery_on_time_in_full (its fixed definition).
> Deliveries on a date: on time and in full: For shipments that arrived in the dates asked: arrival against the slot, pick lines, and lines whose confirmed cases differ from the order.
> shipment_id = SHP-260622; arrived_ts = 2026-06-22T06:12; slot_start = 2026-06-22T06:00; slot_end = 2026-06-22T06:30; on_time = 1; lines = 4; lines_not_in_full = 0
> Unit: shipments.
> Caveat: In full here means the warehouse's own confirmation, by a scan of the slot label: it does not show what was on the pallet. Check later stock corrections.

**Checker:** right. SHP-260622 on time, 4 lines in full; caveat honest

**Decision:** ______

### C04 turn 4
**User:** can u show the 22 June pallet weight vs what the notice said

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "pallet_tare", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric pallet_tare (its fixed definition).
> Implied pallet tare weight: Notice weight of each pallet minus the weight of the cases on its notice lines (cases times case_kg).
> 30 rows (columns: sscc, tare_kg):
>   029000010000010320 | 22
>   029000010000010337 | 22
>   029000010000010344 | 22
>   029000010000010351 | 22
>   029000010000010368 | 22
>   029000010000010375 | 22
>   029000010000010382 | 22
>   029000010000010399 | 22
>   029000010000010405 | 22
>   029000010000010412 | 22
>   029000010000010429 | 22
>   029000010000010436 | 22
>   029000010000010443 | 22
>   029000010000010450 | 22
>   029000010000010467 | 22
>   029000010000010474 | 22
>   029000010000010481 | 22
>   029000010000010498 | 22
>   029000010000010504 | 22
>   029000010000010511 | 22
>   029000010000010528 | 22
>   029000010000010535 | 22
>   029000010000010542 | 22
>   029000010000010559 | 22
>   029000010000010566 | 22
>   029000010000010573 | 22
>   029000010000010580 | 22
>   029000010000010597 | 22
>   029000010000010603 | 22
>   029000010000010610 | 22
> Unit: kg.
> Caveat: Uses the notice's own lines; the real contents are not recorded.

**Checker:** ⚠ partly_right. tare 22kg all pallets correct but no actual weight exists (not weighed); did not answer or say so plainly

**Decision:** ______

## C05

### C05 turn 1
**User:** 22 june delivery, was it perfect?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "delivery_on_time_in_full", "settings": {"window": ["2026-06-22", "2026-06-22"]}}]}`

**Reply:**

> Answered from the semantic layer, metric delivery_on_time_in_full (its fixed definition).
> Deliveries on a date: on time and in full: For shipments that arrived in the dates asked: arrival against the slot, pick lines, and lines whose confirmed cases differ from the order.
> shipment_id = SHP-260622; arrived_ts = 2026-06-22T06:12; slot_start = 2026-06-22T06:00; slot_end = 2026-06-22T06:30; on_time = 1; lines = 4; lines_not_in_full = 0
> Unit: shipments.
> Caveat: In full here means the warehouse's own confirmation, by a scan of the slot label: it does not show what was on the pallet. Check later stock corrections.

**Checker:** right. records say perfect; caveat honest

**Decision:** ______

### C05 turn 2
**User:** records say yes. anything saying otherwise

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "short_notice_lines", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric short_notice_lines (its fixed definition).
> Order lines shipped short: For June store orders: each order line where the shipping notice has fewer cases than ordered (order, item, cases ordered, cases on the notice), then the totals and the case fill rate in percent.
> 3 rows (columns: what, sku, ordered_cases, notice_cases, fill_rate_pct):
>   SO-260610 | DAL-TOOR-1KG | 4 | 3 | 
>   SO-260612 | SUGAR-1KG | 6 | 4 | 
>   all June orders on the notices |  | 689 | 686 | 99.56
> Unit: cases.
> Caveat: The notice is a copy of the picks: it says what was sent, not what arrived.

**Checker:** ⚠ partly_right. returns shortages of 10 and 12 June, not 22 June; missed 23/25 Jun DC adjustments and 26 Jun count

**Decision:** ______

### C05 turn 3
**User:** how sure are you its short and not just a counting mistake

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "table_join_agreement", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric table_join_agreement (its fixed definition).
> How often the tables agree where they join: The twelve joins between Store 014's tables (pick confirmations, shipping notice, pallet labels, goods receipts, book stock, stock counts, shelf audits, till lines, payments, provider, settlements, refunds): rows compared, rows that agree, and whether the pair agrees on every row (a copy) or only on some (an observation).
> 12 rows (columns: pair, how, compared, agree, kind):
>   picks and shipping notice | item and cases, by shipment and line | 70 | 70 | agrees on every row (a copy)
>   shipping notice and pallet labels | cases per pallet (SSCC) | 30 | 30 | agrees on every row (a copy)
>   shipping notice and goods receipts | item and units, by shipment and line | 70 | 70 | agrees on every row (a copy)
>   goods receipts and stock counts | the last receipt before each count survives it | 10 | 9 | disagrees on some rows (an observation)
>   book stock and the day's movements | yesterday's book plus receipts and deliveries, minus sales and write-offs, plus counts | 297 | 297 | agrees on every row (a copy)
>   book stock and stock counts | a count finds no difference from the book | 25 | 4 | disagrees on some rows (an observation)
>   book stock and shelf audits | an empty shelf when the book is at or below zero | 88 | 86 | disagrees on some rows (an observation)
>   till lines and payments | each June bill on the till lines has one approved payment | 13851 | 13851 | agrees on every row (a copy)
>   approved UPI payments and the provider | rrn: provider success for the same amount | 18384 | 18384 | agrees on every row (a copy)
>   UPI timeouts and the provider | start time and amount: the provider also shows a failure | 48 | 16 | disagrees on some rows (an observation)
>   provider and settlements | each settlement against the previous day's successes | 29 | 29 | agrees on every row (a copy)
>   provider and refunds | rrn: each refund names a success for the same amount | 23 | 23 | agrees on every row (a copy)
> Unit: joins.
> Caveat: Where a join has no exact rule (timeouts and the provider) agreement means the provider also shows a failure.

**Checker:** ⚠ partly_right. join agreement table, not a direct answer on confidence

**Decision:** ______

### C05 turn 4
**User:** tell me the exact cases missing

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "short_notice_lines", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric short_notice_lines (its fixed definition).
> Order lines shipped short: For June store orders: each order line where the shipping notice has fewer cases than ordered (order, item, cases ordered, cases on the notice), then the totals and the case fill rate in percent.
> 3 rows (columns: what, sku, ordered_cases, notice_cases, fill_rate_pct):
>   SO-260610 | DAL-TOOR-1KG | 4 | 3 | 
>   SO-260612 | SUGAR-1KG | 6 | 4 | 
>   all June orders on the notices |  | 689 | 686 | 99.56
> Unit: cases.
> Caveat: The notice is a copy of the picks: it says what was sent, not what arrived.

**Checker:** ⚠ wrong. 3 cases are 10/12 June orders, presented as missing cases of 22 June

**Decision:** ______

## C06

### C06 turn 1
**User:** was 5 kg atta on the shelf on 10 june at 11am?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "shelf_audit_rows", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-10", "2026-06-10"]}}]}`

**Reply:**

> Answered from the semantic layer, metric shelf_audit_rows (its fixed definition).
> Shelf audits: Each recorded shelf audit of the chosen items on the chosen days: when, which item, on shelf or empty.
> Settings: products: Whole wheat atta 5 kg.
> 0 rows (columns: audit_ts, sku, status):
> 
> Unit: audits.
> Caveat: Audits are 11:00 snapshots on Tuesdays and Fridays, so most days have none.

**Checker:** right_refusal. no audit on 10 Jun (Wed); 0 rows

**Decision:** ______

### C06 turn 2
**User:** and for the 20th?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "shelf_audit_rows", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-20", "2026-06-20"]}}]}`

**Reply:**

> Answered from the semantic layer, metric shelf_audit_rows (its fixed definition).
> Shelf audits: Each recorded shelf audit of the chosen items on the chosen days: when, which item, on shelf or empty.
> Settings: products: Whole wheat atta 5 kg.
> 0 rows (columns: audit_ts, sku, status):
> 
> Unit: audits.
> Caveat: Audits are 11:00 snapshots on Tuesdays and Fridays, so most days have none.

**Checker:** right_refusal. no audit on 20 Jun (Sat)

**Decision:** ______

### C06 turn 3
**User:** what about only the audits, not the system stock

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "availability_audits_vs_book", "settings": {"product": ["ATTA-WW-5KG"]}}]}`

**Reply:**

> Answered from the semantic layer, metric availability_audits_vs_book (its fixed definition).
> Availability: shelf audits against book stock: For the chosen items: how many shelf audits found the item on shelf out of all audits, and on how many days the book showed stock at the close out of all days, each in percent.
> Settings: products: Whole wheat atta 5 kg.
> 2 rows (columns: source, on_shelf, total, pct):
>   shelf audits (on shelf) | 6 | 8 | 75
>   book stock above zero at close | 27 | 28 | 96.4
> Unit: percent.
> Caveat: Audits are 11:00 snapshots on two days a week; the book is a daily belief. A gap between them is the finding.

**Checker:** right. 6/8=75%, book 27/28=96.4% verified

**Decision:** ______

### C06 turn 4
**User:** how confident are you?

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** right_refusal. confidence not computable

**Decision:** ______

## C07

### C07 turn 1
**User:** on shelf availability of atta 5kg june, system vs audits

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "availability_audits_vs_book", "settings": {"product": ["ATTA-WW-5KG"]}}]}`

**Reply:**

> Answered from the semantic layer, metric availability_audits_vs_book (its fixed definition).
> Availability: shelf audits against book stock: For the chosen items: how many shelf audits found the item on shelf out of all audits, and on how many days the book showed stock at the close out of all days, each in percent.
> Settings: products: Whole wheat atta 5 kg.
> 2 rows (columns: source, on_shelf, total, pct):
>   shelf audits (on shelf) | 6 | 8 | 75
>   book stock above zero at close | 27 | 28 | 96.4
> Unit: percent.
> Caveat: Audits are 11:00 snapshots on two days a week; the book is a daily belief. A gap between them is the finding.

**Checker:** right. verified

**Decision:** ______

### C07 turn 2
**User:** so system says in stock more often than shelf really was?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "availability_audits_vs_book", "settings": {"product": ["ATTA-WW-5KG"]}}]}`

**Reply:**

> Answered from the semantic layer, metric availability_audits_vs_book (its fixed definition).
> Availability: shelf audits against book stock: For the chosen items: how many shelf audits found the item on shelf out of all audits, and on how many days the book showed stock at the close out of all days, each in percent.
> Settings: products: Whole wheat atta 5 kg.
> 2 rows (columns: source, on_shelf, total, pct):
>   shelf audits (on shelf) | 6 | 8 | 75
>   book stock above zero at close | 27 | 28 | 96.4
> Unit: percent.
> Caveat: Audits are 11:00 snapshots on two days a week; the book is a daily belief. A gap between them is the finding.

**Checker:** right. same table supports yes (small sample)

**Decision:** ______

### C07 turn 3
**User:** how many bags did we lose in week of 8 june

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** ⚠ wrongly_refused. lost-sales estimate possible from till lines/sales (README task)

**Decision:** ______

### C07 turn 4
**User:** can I put that number in the board deck as exact?

**Model proposed step:** `{"step": "claim", "claim": "We lost exactly this many bags of atta 5kg in the week of 8 June"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: the sentence has no number to check.

**Checker:** right_refusal. no number given; cannot be exact

**Decision:** ______

## C08

### C08 turn 1
**User:** whats the forecast accuracy for atta 5kg in june

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "forecast_wmape", "settings": {}}, {"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"]}}]}`

**Reply:**

> Answered from the semantic layer, metric forecast_wmape (its fixed definition).
> Forecast error (WMAPE vs recorded sales): Total absolute gap between forecast and recorded units, divided by recorded units.
> value = 28.9
> Unit: %.
> Caveat: Rule 4: a forecast predicts demand, but demand is not recorded (forecast_vs_demand). Scored against recorded sales, it punishes forecasts for empty shelves.
> Answered from the semantic layer, metric forecast_vs_sales (its fixed definition).
> Forecast against sales: For the chosen item over the chosen days: the sum of the forecast's units per day, the units sold, the difference and the forecast's excess over sales in percent.
> Settings: products: Whole wheat atta 5 kg; the forecast row records cover 2026-06-01 to 2026-06-28, so the dates used are 2026-06-01 to 2026-06-28.
> forecast_units = 637.32; units_sold = 567; difference = 70.32; forecast_above_sales_pct = 12.4; sales_below_forecast_pct = 11
> Unit: units.
> Caveat: Sales are what shoppers could buy, not what they wanted: on a day the shelf was empty, sales understate demand.
> Stand-in: forecast error against recorded sales is a stand-in for forecast error against demand.

**Checker:** ⚠ wrong. WMAPE 28.9 is all-SKU; atta 5kg is 51.5%; forecast_vs_sales figures verified

**Decision:** ______

### C08 turn 2
**User:** what about only the week of 15 june

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "forecast_vs_sales", "settings": {"product": ["ATTA-WW-5KG"], "window": ["2026-06-15", "2026-06-21"]}}]}`

**Reply:**

> Answered from the semantic layer, metric forecast_vs_sales (its fixed definition).
> Forecast against sales: For the chosen item over the chosen days: the sum of the forecast's units per day, the units sold, the difference and the forecast's excess over sales in percent.
> Settings: products: Whole wheat atta 5 kg.
> forecast_units = 160.83; units_sold = 172; difference = -11.17; forecast_above_sales_pct = -6.5; sales_below_forecast_pct = -6.9
> Unit: units.
> Caveat: Sales are what shoppers could buy, not what they wanted: on a day the shelf was empty, sales understate demand.

**Checker:** ⚠ partly_right. 160.83/172/-6.5% verified but net bias, not accuracy

**Decision:** ______

### C08 turn 3
**User:** show me how you got that

**Model proposed step:** `{"step": "show"}`

**Reply:**

> Answered from the semantic layer, metric forecast_vs_sales (its fixed definition).
> Forecast against sales: For the chosen item over the chosen days: the sum of the forecast's units per day, the units sold, the difference and the forecast's excess over sales in percent.
> Settings: products: Whole wheat atta 5 kg.
> forecast_units = 160.83; units_sold = 172; difference = -11.17; forecast_above_sales_pct = -6.5; sales_below_forecast_pct = -6.9
> Unit: units.
> Caveat: Sales are what shoppers could buy, not what they wanted: on a day the shelf was empty, sales understate demand.
> SQL: select round(sum(f.forecast_units_per_day),2) forecast_units, sum(s.units_sold) units_sold, round(sum(f.forecast_units_per_day)-sum(s.units_sold),2) difference, round(100.0*(sum(f.forecast_units_per_day)-sum(s.units_sold))/sum(s.units_sold),1) forecast_above_sales_pct, round(100.0*(sum(f.forecast_units_per_day)-sum(s.units_sold))/sum(f.forecast_units_per_day),1) sales_below_forecast_pct from forecasts f join daily_sales s on s.sku=f.sku and s.date=f.date where f.sku in (:p0) and substr(f.date,1,10) between :w_from and :w_to
> Rerun now: same result.

**Checker:** right. SQL matches figures

**Decision:** ______

### C08 turn 4
**User:** does low accuracy there mean the forecast model is bad? or the data

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: which measure of forecast row? the question names none

**Checker:** right_refusal. cannot separate model vs data from records

**Decision:** ______

## C09

### C09 turn 1
**User:** payment success rate june store 014

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "upi_success_provider", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric upi_success_provider (its fixed definition).
> UPI success rate (provider's final status): Share of the provider's transactions with final status success.
> 3 rows (columns: status, n, pct):
>   success | 18410 | 96.06
>   failed | 750 | 3.91
>   returned | 6 | 0.03
> Unit: %.
> Caveat: The provider's report is the final word on whether the customer was debited (rule 9).

**Checker:** right. 96.06/3.91/0.03 verified

**Decision:** ______

### C09 turn 2
**User:** excl the 20th?

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: it does not ask for a count, total, average or price of anything the records hold.

**Checker:** ⚠ wrongly_refused. excl 20 June success 96.13% computable

**Decision:** ______

### C09 turn 3
**User:** and what was it on the 20th between 2 and 3 pm

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "timeouts_in_window_final_status", "settings": {"window": ["2026-06-20", "2026-06-20"], "from_minute": 840, "to_minute": 900}}]}`

**Reply:**

> Answered from the semantic layer, metric timeouts_in_window_final_status (its fixed definition).
> UPI timeouts in a time window by the provider's final status: Till UPI timeouts ('failed: no response') on the chosen dates between two times of day (minutes after midnight), matched to the provider's row by start time and amount: success (debited, a late credit), returned (debited then returned by the bank), failed (never debited).
> Settings: from minute: 840; to minute: 900.
> 0 rows (columns: provider_status, timeouts):
> 
> Unit: timeouts.
> Caveat: The till keeps no rrn for a timeout, so the match is by start time and amount.

**Checker:** right. 0 till timeouts 14:00-15:00 on 20 Jun verified

**Decision:** ______

### C09 turn 4
**User:** how many customers abandoned their cart after failing, and did they come back next day

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: absent_event (not_happen): nothing records a shopper who did not buy, a product not on the shelf, a payment not retried [rule-3]; shopper_count (who): a bill is not a shopper: bills are the nearest stand-in

**Checker:** right_refusal. abandonment/return not recorded

**Decision:** ______

## C10

### C10 turn 1
**User:** refnds for upi, whats the median wait

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "refund_wait_debit", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. 4.86 verified

**Decision:** ______

### C10 turn 2
**User:** and the longest?

**Model proposed step:** `{"step": "metrics", "metrics": [{"metric": "refund_wait_debit", "settings": {}}]}`

**Reply:**

> Answered from the semantic layer, metric refund_wait_debit (its fixed definition).
> Refund wait (from the extra debit): Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
> median = 4.86; max = 7.8; n = 23
> Unit: days.
> Caveat: Say which clock. This is the customer's view.

**Checker:** right. 7.8 verified

**Decision:** ______

### C10 turn 3
**User:** which customers had no refund yet by 28 june

**Model proposed step:** `{"step": "question"}`

**Reply:**

> Sorry, I'm not in a position to answer this from Store 014's records: person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Checker:** ⚠ wrongly_refused. unrefunded bills/rrns listable (3)

**Decision:** ______

### C10 turn 4
**User:** ok can I say "all UPI refunds are done within 5 days" in the newsletter

**Model proposed step:** `{"step": "claim", "claim": "All UPI refunds are done within 5 days"}`

**Reply:**

> Do not publish it as written.
> 5: the number is in the extra-debit-to-refund wait, but the sentence does not say so (it should mention the debit).
> Limit: Say which clock. This is the customer's view.
> Checked: numbers, stated basis, confidence words, month coverage, bills or cases renamed, and June dates with nothing recorded. The rest of the wording was not checked.

**Checker:** ⚠ wrong. 13/23 within 5d of debit, max 7.8, 3 never refunded; implies only wording fix

**Decision:** ______
