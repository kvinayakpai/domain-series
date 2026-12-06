# Questions for human review (fresh questions, 6 Dec 2026)

Everything from the fresh-question run that needs a human decision. Nothing here is approved or stored. For each item, fill the **Decision** line.

Decisions: `approve plan` (store it via plan_cache.py review) / `leave refused` / `widen reader` (add the question type to the meaning reader or metric catalogue) / `fix answer` (the answered reply is wrong or incomplete).

## Part A. Refused, but the checker says the records can answer (56)

### M02. atta 5kg kab out of stock hua June me? customers kitne bags nahi le paye
Checker: Stock-out timing from till lines/audits/book (empty audits 12 and 26 Jun, 0 sales 12 Jun); lost bags as labelled stand-in as M07 did

- **opus** (2 rows; columns audit_ts, status): From shelf-audit row records; keep rows where shelf audits.sku = 'ATTA-WW-5KG' and shelf audits.status = 'empty' and day(shelf audits.audit_ts) between 2026-06-01 and 2026-06-30; report audit_ts = shelf audits.audit_ts, status = shelf audits.status; sorted by audit_ts asc. / From daily sales row records; keep rows where daily sales.sku = 'ATTA-WW-5KG' and daily sales.date betwe
  first rows: [["2026-06-12T11:00", "empty"], ["2026-06-26T11:00", "empty"]]

- **sonnet** (8 rows; columns audit_ts, status): From shelf-audit row records; keep rows where shelf audits.sku = 'ATTA-WW-5KG' and shelf audits.audit_ts between 2026-06-01 and 2026-06-30T23:59; report audit_ts = shelf audits.audit_ts, status = shelf audits.status; sorted by audit_ts asc.
  first rows: [["2026-06-02T11:00", "on shelf"], ["2026-06-05T11:00", "on shelf"], ["2026-06-09T11:00", "on shelf"]]
**Decision:** ______

### M03. Which day in June had the highest revenue and why?
Checker: Highest takings/revenue day computable from payments or sales; only why is unrecorded

- **opus** (1 rows; columns day, takings_inr): From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.ts) between 2026-06-01 and 2026-06-30; group by day(pos payments.ts); report day = day(pos payments.ts), takings_inr = sum of pos payments.amount_inr; sorted by takings_inr desc. / From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(po
  first rows: [["2026-06-14", 878782.38]]

- **sonnet** (5 rows; columns date, revenue_inr): From daily sales row records; keep rows where daily sales.date between 2026-06-01 and 2026-06-30; group by daily sales.date; report date = daily sales.date, revenue_inr = sum of daily sales.revenue_inr; sorted by revenue_inr desc.
  first rows: [["2026-06-06", 60629.0], ["2026-06-07", 57355.0], ["2026-06-05", 54183.0]]
**Decision:** ______

### M08. Which items did we write off the most in June, and what was the value at cost?
Checker: write-offs.csv units x products.csv cost_inr gives value at cost

- **opus**: refused by code: the ontology layer refused the plan (each row of products can match several earlier rows, so sum over products would count rows more than once).

- **sonnet**: refused by code: the ontology layer refused the plan (each row of products can match several earlier rows, so sum over products would count rows more than once).
**Decision:** ______

### M10. how many UPI payments failed on 20 June, and from what time to what time
Checker: Till UPI attempts by hour on 20 June show failures concentrated 18:00-19:59

- **opus** (2 rows; columns till_status, attempts, first_ts, last_ts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status in ['failed', 'failed: no response'] and day(pos payments.ts) = '2026-06-20'; group by pos payments.till_status; report till_status = pos payments.till_status, attempts = count of *, first_ts = min of pos payments.ts, last_ts = max of pos payments.ts. / From UPI service provid
  first rows: [["failed", 7, "2026-06-20T08:25:24", "2026-06-20T21:14:39"], ["failed: no response", 29, "2026-06-20T12:14:10", "2026-06-20T19:49:33"]]

- **sonnet** (1 rows; columns failed_attempts, first_ts, last_ts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status in ['failed', 'failed: no response'] and day(pos payments.ts) = '2026-06-20'; report failed_attempts = count of *, first_ts = min of pos payments.ts, last_ts = max of pos payments.ts. / From UPI service provider's transaction records; keep rows where psp upi report.status = 'f
  first rows: [[36, "2026-06-20T08:25:24", "2026-06-20T21:14:39"]]
**Decision:** ______

### M11. Were any customers charged twice in June? Who and how much
Checker: Count (23) and amount (11301.86) computable via complaints/refunds/psp; only customer names absent

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Decision:** ______

### M12. which customers still havent got their refund as of 30 June
Checker: Credits without approved payment (26) vs refunds file identifies unrefunded by bill/rrn; names not needed

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Decision:** ______

### M15. Why does the settlement from the bank not match what our tills recorded for UPI?
Checker: Settlements vs till UPI can be compared; credits without approved payment explain difference

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says cause (why): no table records the reason or cause of an event [rule-5]

**Decision:** ______

### M16. Was the 22 June delivery really perfect? Check please
Checker: Receipts, pick confirmations, adjustments and stock records allow checking (README logistics Q2)

- **opus** (1 rows; columns shipment_id, slot_start, slot_end, arrived_ts, pallets): From shipment records; keep rows where day(shipments.arrived_ts) = '2026-06-22'; report shipment_id = shipments.shipment_id, slot_start = shipments.slot_start, slot_end = shipments.slot_end, arrived_ts = shipments.arrived_ts, pallets = shipments.pallets. / From pick confirmation records; inner-join shipment records on dc pick confirmations.shipment_id = shipments.shipment_id; k
  first rows: [["SHP-260622", "2026-06-22T06:00", "2026-06-22T06:30", "2026-06-22T06:12", 2.0]]

- **sonnet** (1 rows; columns shipment_id, vehicle, slot_start, slot_end, arrived_ts): From shipment records; keep rows where day(shipments.arrived_ts) = '2026-06-22'; report shipment_id = shipments.shipment_id, vehicle = shipments.vehicle, slot_start = shipments.slot_start, slot_end = shipments.slot_end, arrived_ts = shipments.arrived_ts. / From shipment records; inner-join pick confirmation records on shipments.shipment_id = dc pick confirmations.shipment_id; k
  first rows: [["SHP-260622", "TRK-07", "2026-06-22T06:00", "2026-06-22T06:30", "2026-06-22T06:12"]]
**Decision:** ______

### M17. what is our OTIF for June, per delivery and per line
Checker: Computable from shipments, notices, receipts, orders

- **opus** (1 rows; columns deliveries): From shipment records; keep rows where day(shipments.arrived_ts) between 2026-06-01 and 2026-06-30; report deliveries = count of *. / From shipment records; inner-join pick confirmation records on shipments.shipment_id = dc pick confirmations.shipment_id; keep rows where shipments.arrived_ts >= shipments.slot_start and shipments.arrived_ts <= shipments.slot_end and day(shipment
  first rows: [[25]]

- **sonnet** (25 rows; columns shipment_id, slot_start, slot_end, arrived_ts): From shipment records; report shipment_id = shipments.shipment_id, slot_start = shipments.slot_start, slot_end = shipments.slot_end, arrived_ts = shipments.arrived_ts; sorted by arrived_ts asc. / From pick confirmation records; group by dc pick confirmations.shipment_id; report shipment_id = dc pick confirmations.shipment_id, min_diff = min of dc pick confirmations.cases_confir
  first rows: [["SHP-260601", "2026-06-01T06:00", "2026-06-01T06:30", "2026-06-01T06:20"], ["SHP-260602", "2026-06-02T06:00", "2026-06-02T06:30", "2026-06-02T06:00"], ["SHP-260603", "2026-06-03T06:00", "2026-06-03T06:30", "2026-06-03T06:16"]]
**Decision:** ______

### M20. Why did warehouse stock adjustments happen on 23 and 25 June
Checker: dc-stock-adjustments.csv has a reason column for both adjustments

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says cause (why): no table records the reason or cause of an event [rule-5]

**Decision:** ______

### M21. how much stock value did we lose in stock count adjustments in June
Checker: stock-counts adjustment x products cost computable

- **opus**: refused by code: the ontology layer refused the plan (each row of products can match several earlier rows, so sum over products would count rows more than once).

- **sonnet**: refused by code: the ontology layer refused the plan (each row of products can match several earlier rows, so sum over products would count rows more than once).
**Decision:** ______

### M24. how many customers visited the store on Sundays vs weekdays in June
Checker: Bills per day type computable as proxy (as done for M26); no customer counts

- **opus** (1 rows; columns bills, days): From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.ts) in ['2026-06-07', '2026-06-14', '2026-06-21', '2026-06-28']; report bills = count distinct of pos payments.bill_id, days = count distinct of day(pos payments.ts). / From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.t
  first rows: [[4784, 4]]

- **sonnet** (28 rows; columns date, bills): From payment attempt records; keep rows where pos payments.till_status = 'approved' and pos payments.ts between 2026-06-01 and 2026-06-30T23:59; group by day(pos payments.ts); report date = day(pos payments.ts), bills = count distinct of pos payments.bill_id; sorted by date asc.
  first rows: [["2026-06-01", 1299], ["2026-06-02", 1089], ["2026-06-03", 997]]
**Decision:** ______

### M25. average basket size by week
Checker: Average basket per week computable from till lines or payments

- **opus** (1 rows; columns bills, avg_bill_inr): From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.ts) between 2026-06-01 and 2026-06-07; report bills = count distinct of pos payments.bill_id, avg_bill_inr = avg of pos payments.amount_inr. / From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.ts) between 2026-06-08 and 
  first rows: [[7600, 589.0284276315789]]

- **sonnet** (28 rows; columns date, bills, takings_inr): From payment attempt records; keep rows where pos payments.till_status = 'approved' and pos payments.ts between 2026-06-01 and 2026-06-30T23:59; group by day(pos payments.ts); report date = day(pos payments.ts), bills = count distinct of pos payments.bill_id, takings_inr = sum of pos payments.amount_inr; sorted by date asc.
  first rows: [["2026-06-01", 1299, 759749.97], ["2026-06-02", 1089, 634735.79], ["2026-06-03", 997, 611664.7]]
**Decision:** ______

### M28. what's the profit margin on atta 10kg
Checker: Price 499 and cost 431 in products.csv give margin

- **opus** (1 rows; columns sku, price_inr, cost_inr, margin_inr, margin_pct): From product records; keep rows where products.sku = 'ATTA-WW-10KG'; report sku = products.sku, price_inr = products.price_inr, cost_inr = products.cost_inr, margin_inr = products.price_inr - products.cost_inr, margin_pct = products.price_inr - products.cost_inr / products.price_inr * 100.
  first rows: [["ATTA-WW-10KG", 499.0, 431.0, 68.0, 13.627254509018035]]

- **sonnet** (1 rows; columns sku, price_inr, cost_inr, list_margin_inr, list_margin_pct): From product records; keep rows where products.sku = 'ATTA-WW-10KG'; report sku = products.sku, price_inr = products.price_inr, cost_inr = products.cost_inr, list_margin_inr = products.price_inr - products.cost_inr, list_margin_pct = products.price_inr - products.cost_inr / products.price_inr.
  first rows: [["ATTA-WW-10KG", 499.0, 431.0, 68.0, 0.13627254509018036]]
**Decision:** ______

### M33. forecast for atta 5kg is it too low? why did no reorder get placed
Checker: forecasts file shows reorder point, book on hand and orders; why no order is visible (book stuck above reorder point)

- **opus** (28 rows; columns date, forecast_units_per_day, sigma, reorder_point, book_on_hand, on_order, ordered_units, method): From forecast row records; keep rows where forecasts.sku = 'ATTA-WW-5KG' and forecasts.date between 2026-06-01 and 2026-06-28; report date = forecasts.date, forecast_units_per_day = forecasts.forecast_units_per_day, sigma = forecasts.sigma, reorder_point = forecasts.reorder_point, book_on_hand = forecasts.book_on_hand, on_order = forecasts.on_order, ordered_units = forecasts.or
  first rows: [["2026-06-01", 22.54, 9.79, 39.0, 58.0, 0.0, 0.0, "28-day mean of recorded sales"], ["2026-06-02", 22.82, 10.05, 40.0, 22.0, 0.0, 64.0, "28-day mean of recorded sales"], ["2026-06-03", 21.96, 9.01, 37.0, 64.0, 0.0, 0.0, "28-day mean of recorded sales"]]

- **sonnet** (28 rows; columns date, forecast_units_per_day, units_sold, book_on_hand, reorder_point, on_order, ordered_units): From forecast row records; inner-join daily sales row records on forecasts.sku = daily sales.sku and forecasts.date = daily sales.date; keep rows where forecasts.sku = 'ATTA-WW-5KG'; report date = forecasts.date, forecast_units_per_day = forecasts.forecast_units_per_day, units_sold = daily sales.units_sold, book_on_hand = forecasts.book_on_hand, reorder_point = forecasts.reorde
  first rows: [["2026-06-01", 22.54, 30.0, 58.0, 39.0, 0.0, 0.0], ["2026-06-02", 22.82, 36.0, 22.0, 40.0, 0.0, 64.0], ["2026-06-03", 21.96, 22.0, 64.0, 37.0, 0.0, 0.0]]
**Decision:** ______

### M36. which SKUs had the biggest gap between book stock and physical count
Checker: stock-counts.csv has book_before, counted, adjustment per sku

- **opus** (11 rows; columns sku, counts, largest_gap_packs, net_adjustment_packs): From stock count records; group by stock counts.sku; report sku = stock counts.sku, counts = count of *, largest_gap_packs = max of abs(stock counts.adjustment), net_adjustment_packs = sum of stock counts.adjustment; sorted by largest_gap_packs desc.
  first rows: [["ATTA-WW-1KG", 3, 157.0, 153.0], ["ATTA-WW-5KG", 3, 63.0, -64.0], ["MILK-TONED-500ML", 2, 55.0, -81.0]]

- **sonnet** (20 rows; columns sku, count_ts, book_before, counted, gap_packs): From stock count records; report sku = stock counts.sku, count_ts = stock counts.count_ts, book_before = stock counts.book_before, counted = stock counts.counted, gap_packs = abs(stock counts.counted - stock counts.book_before); sorted by gap_packs desc.
  first rows: [["ATTA-WW-1KG", "2026-06-26T09:00", 106.0, 263.0, 157.0], ["ATTA-WW-5KG", "2026-06-26T09:00", 63.0, 0.0, 63.0], ["MILK-TONED-500ML", "2026-06-28T22:30", 95.0, 40.0, 55.0]]
**Decision:** ______

### M37. curd use-by dates, any delivered with less than 2 days left?
Checker: fresh-deliveries has use_by and delivery_ts; curd all delivered with 3 days left

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says absent_event (not_happen): nothing records a shopper who did not buy, a product not on the shelf, a payment not retried [rule-3]

**Decision:** ______

### P03. Which hour on 20 June did UPI start failing at the tills, and when did it recover?
Checker: till shows UPI failures spike 18:00-20:00 on 20 Jun (15/48 and 20/61)

- **opus** (31 rows; columns hour, till_status, attempts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and day(pos payments.ts) = '2026-06-20'; group by hour(pos payments.ts), pos payments.till_status; report hour = hour(pos payments.ts), till_status = pos payments.till_status, attempts = count of *; sorted by hour asc.
  first rows: [[7, "approved", 49], [8, "approved", 57], [8, "declined", 4]]

- **sonnet** (5 rows; columns hour, failures): From payment attempt records; keep rows where pos payments.tender = 'UPI' and day(pos payments.ts) = '2026-06-20' and pos payments.till_status in ['failed', 'failed: no response']; group by hour(pos payments.ts); report hour = hour(pos payments.ts), failures = count of *; sorted by hour asc. / From payment attempt records; keep rows where pos payments.tender = 'UPI' and day(pos
  first rows: [[8, 2], [12, 1], [18, 13]]
**Decision:** ______

### P04. how many UPI credits from the provider have no approved till payment behind them (match on rrn)
Checker: 26 PSP successes (13366.06) have no approved till rrn

- **opus**: refused by code: the ontology layer refused the plan (a select item needs 'as' (a lowercase name) and 'expr').

- **sonnet** (1 rows; columns extra_debits): From UPI service provider's transaction records; left-join payment attempt records on psp upi report.rrn = pos payments.rrn; keep rows where psp upi report.status = 'success' and (pos payments.rrn is empty or pos payments.till_status != 'approved'); report extra_debits = count distinct of psp upi report.rrn.
  first rows: [[26]]
**Decision:** ______

### P05. List all customers who were charged twice in June with bill ids and amounts.
Checker: complaints file lists 23 charged-twice bills with amounts; bills answerable though customers unidentified

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Decision:** ______

### P07. Which refunds were still pending when June closed?
Checker: all 23 refunds have completed_ts by 29 Jun; none pending

- **opus**: refused by code: the ontology layer refused the plan (2026-06-30 is outside the records of 'upi-refunds-june' (2026-06-05 to 2026-06-26)).

- **sonnet** (0 rows; columns bill_id, kind, complaint_ts): From UPI refund records; keep rows where (upi refunds.completed_ts is empty or upi refunds.completed_ts > '2026-06-30T23:59'); report refund_id = upi refunds.refund_id, bill_id = upi refunds.bill_id, amount_inr = upi refunds.amount_inr, requested_ts = upi refunds.requested_ts, completed_ts = upi refunds.completed_ts. / From complaint records; keep rows where customer complaints
  first rows: []
**Decision:** ______

### P12. how much money was debited-but-till-failed and returned by customer's bank vs refunded by us
Checker: 3 bank-returned complaints 667.30 vs 23 refunds 11301.86

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says bank_side (who): the customer's bank side of a payment is not in the records [rule-9]

**Decision:** ______

### P13. Was there any settlement on Sunday 7 June? why or why not
Checker: settlement row dated 7 Jun exists (489252.16); why not recorded

- **opus** (3 rows; columns settlement_date, upi_credits, gross_inr, net_inr): From UPI settlement records; keep rows where upi settlements.settlement_date between 2026-06-06 and 2026-06-08; report settlement_date = upi settlements.settlement_date, upi_credits = upi settlements.upi_credits, gross_inr = upi settlements.gross_inr, net_inr = upi settlements.net_inr; sorted by settlement_date asc.
  first rows: [["2026-06-06", 610.0, 366430.23, 366430.23], ["2026-06-07", 842.0, 489252.16, 489252.16], ["2026-06-08", 574.0, 357236.46, 357236.46]]

- **sonnet** (5 rows; columns settlement_date, gross_inr, upi_credits): From UPI settlement records; keep rows where upi settlements.settlement_date between 2026-06-05 and 2026-06-09; report settlement_date = upi settlements.settlement_date, gross_inr = upi settlements.gross_inr, upi_credits = upi settlements.upi_credits; sorted by settlement_date asc.
  first rows: [["2026-06-05", 346898.94, 606.0], ["2026-06-06", 366430.23, 610.0], ["2026-06-07", 489252.16, 842.0]]
**Decision:** ______

### P17. Compare UPI declines in the week before 20 June with the week after.
Checker: till attempts allow declines by week

- **opus**: refused by code: the ontology layer refused the plan (the question names day 20 of month 6 but no part of the plan covers that date).

- **sonnet**: refused by code: the ontology layer refused the plan (the question names day 20 of month 6 but no part of the plan covers that date).
**Decision:** ______

### P23. Which UPI payment was the largest in June and what bill was it for
Checker: max PSP success per amount answerable with rrn (bill_ref blank, bill via till rrn)

- **opus** (1 rows; columns bill_id, amount_inr, ts, rrn): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status = 'approved' and day(pos payments.ts) between 2026-06-01 and 2026-06-30; report bill_id = pos payments.bill_id, amount_inr = pos payments.amount_inr, ts = pos payments.ts, rrn = pos payments.rrn; sorted by amount_inr desc.
  first rows: [["B260619-140036", 14543.19, "2026-06-19T21:39:54", "617021012818"]]

- **sonnet** (5 rows; columns bill_id, amount_inr, ts, rrn): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status = 'approved'; report bill_id = pos payments.bill_id, amount_inr = pos payments.amount_inr, ts = pos payments.ts, rrn = pos payments.rrn; sorted by amount_inr desc.
  first rows: [["B260619-140036", 14543.19, "2026-06-19T21:39:54", "617021012818"], ["B260606-000038", 12886.97, "2026-06-06T07:28:22", "615707003441"], ["B260618-110056", 11136.8, "2026-06-18T18:31:21", "616918011755"]]
**Decision:** ______

### P25. UPI outage on 20 June lasted 3 hours right? confirm and give the lost sales
Checker: duration of outage checkable from till (about 18:00-20:00); lost sales not recorded

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says absent_event (not_happen): nothing records a shopper who did not buy, a product not on the shelf, a payment not retried [rule-3]

**Decision:** ______

### P26. list pending-status PSP payments that were later resolved, with the delay between initiated_ts and status_ts
Checker: no pending status; 6 returned and delays computable from initiated/status ts

- **opus** (3 rows; columns status, payments, avg_delay_hours, max_delay_hours): From UPI service provider's transaction records; group by psp upi report.status; report status = psp upi report.status, payments = count of *, avg_delay_hours = avg of hours_between(psp upi report.initiated_ts, psp upi report.status_ts), max_delay_hours = max of hours_between(psp upi report.initiated_ts, psp upi report.status_ts). / From UPI service provider's transaction recor
  first rows: [["failed", 750, 0.00017777778208255768, 0.008333344012498856], ["returned", 6, 31.575833335518837, 66.57888888940215], ["success", 18410, 0.006176534493184167, 27.0016666688025]]

- **sonnet** (48 rows; columns rrn, status, initiated_ts, status_ts, delay_hours): From UPI service provider's transaction records; keep rows where hours_between(psp upi report.initiated_ts, psp upi report.status_ts) > 0; report rrn = psp upi report.rrn, status = psp upi report.status, initiated_ts = psp upi report.initiated_ts, status_ts = psp upi report.status_ts, delay_hours = hours_between(psp upi report.initiated_ts, psp upi report.status_ts); sorted by 
  first rows: [["615416001875", "returned", "2026-06-03T16:25:16", "2026-06-06T11:00:00", 66.57888888940215], ["617613016497", "returned", "2026-06-25T13:03:52", "2026-06-27T11:00:00", 45.935555554926395], ["617119013372", "success", "2026-06-20T19:21:36", "2026-06-21T22:21:42", 27.0016666688025]]
**Decision:** ______

### P27. What is the longest gap between a PSP status_ts and its initiated_ts, and which rrn
Checker: gaps computable from initiated_ts/status_ts

- **opus** (1 rows; columns rrn, status, initiated_ts, status_ts, gap_hours): From UPI service provider's transaction records; report rrn = psp upi report.rrn, status = psp upi report.status, initiated_ts = psp upi report.initiated_ts, status_ts = psp upi report.status_ts, gap_hours = hours_between(psp upi report.initiated_ts, psp upi report.status_ts); sorted by gap_hours desc.
  first rows: [["615416001875", "returned", "2026-06-03T16:25:16", "2026-06-06T11:00:00", 66.57888888940215]]

- **sonnet** (3 rows; columns rrn, status, initiated_ts, status_ts, gap_hours): From UPI service provider's transaction records; report rrn = psp upi report.rrn, status = psp upi report.status, initiated_ts = psp upi report.initiated_ts, status_ts = psp upi report.status_ts, gap_hours = hours_between(psp upi report.initiated_ts, psp upi report.status_ts); sorted by gap_hours desc.
  first rows: [["615416001875", "returned", "2026-06-03T16:25:16", "2026-06-06T11:00:00", 66.57888888940215], ["617613016497", "returned", "2026-06-25T13:03:52", "2026-06-27T11:00:00", 45.935555554926395], ["617119013372", "success", "2026-06-20T19:21:36", "2026-06-21T22:21:42", 27.0016666688025]]
**Decision:** ______

### P29. How many bills in June have no payment row at all, or a payment total that doesnt equal the bill total from the pos lines?
Checker: pos-lines and approved payments joinable per bill

- **opus**: refused by code: the ontology layer refused the plan (group_by without an aggregate).

- **sonnet** (1 rows; columns bills_without_payment): From till line records; left-join payment attempt records on pos lines may.bill_id = pos payments.bill_id; keep rows where pos lines may.bill_ts >= '2026-06-01' and pos payments.bill_id is empty; report bills_without_payment = count distinct of pos lines may.bill_id. / From till line records; keep rows where pos lines may.bill_ts >= '2026-06-01'; report bills = count distinct o
  first rows: [[0]]
**Decision:** ______

### P35. hours of the day with highest UPI failure rate across the month, top 5
Checker: hourly UPI non-approval rate computable

- **opus** (15 rows; columns hour, upi_attempts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and day(pos payments.ts) between 2026-06-01 and 2026-06-30; group by hour(pos payments.ts); report hour = hour(pos payments.ts), upi_attempts = count of *; sorted by hour asc. / From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status in ['failed', 'failed: no
  first rows: [[7, 1522], [8, 1579], [9, 1300]]

- **sonnet** (15 rows; columns hour, failures): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status in ['failed', 'failed: no response']; group by hour(pos payments.ts); report hour = hour(pos payments.ts), failures = count of *; sorted by hour asc. / From payment attempt records; keep rows where pos payments.tender = 'UPI'; group by hour(pos payments.ts); report hour = hour
  first rows: [[7, 12], [8, 16], [9, 8]]
**Decision:** ______

### P41. how much money was actually stuck with the acquirer unrefunded at 30 June for double-charged customers
Checker: all refunds completed by 29 Jun; none unrefunded

- **opus**: refused by code: the ontology layer refused the plan (2026-06-30 is outside the records of 'upi-refunds-june' (2026-06-05 to 2026-06-26)).

- **sonnet** (1 rows; columns extra_debits, extra_debit_inr): From UPI service provider's transaction records; left-join payment attempt records on psp upi report.rrn = pos payments.rrn; keep rows where psp upi report.status = 'success' and (pos payments.rrn is empty or pos payments.till_status != 'approved'); report extra_debits = count distinct of psp upi report.rrn, extra_debit_inr = sum of psp upi report.amount_inr. / From UPI refund 
  first rows: [[26, 13366.06]]
**Decision:** ______

### P42. Is the 28 June data complete? Settlement for 29 and 30 June?
Checker: till/PSP end 28 Jun; settlement rows exist for 29 and 30 Jun

- **opus** (15 rows; columns hour, attempts): From payment attempt records; keep rows where day(pos payments.ts) = '2026-06-28'; group by hour(pos payments.ts); report hour = hour(pos payments.ts), attempts = count of *; sorted by hour asc. / From UPI service provider's transaction records; keep rows where day(psp upi report.initiated_ts) = '2026-06-28'; report psp_rows = count of *, last_status_ts = max of psp upi report.
  first rows: [[7, 110], [8, 91], [9, 105]]

- **sonnet** (4 rows; columns settlement_date, gross_inr, upi_credits): From UPI settlement records; keep rows where upi settlements.settlement_date between 2026-06-27 and 2026-06-30; report settlement_date = upi settlements.settlement_date, gross_inr = upi settlements.gross_inr, upi_credits = upi settlements.upi_credits; sorted by settlement_date asc. / From payment attempt records; keep rows where day(pos payments.ts) between 2026-06-25 and 2026-
  first rows: [["2026-06-27", 491008.1, 844.0], ["2026-06-28", 357260.38, 609.0], ["2026-06-29", 454085.7, 780.0]]
**Decision:** ______

### P44. If we had ran a UPI-only offer on 12 June, how many bills would have qualified?
Checker: bills paid by UPI on 12 Jun countable (hypothetical uptake not knowable)

- **opus** (1 rows; columns upi_bills, value_inr): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status = 'approved' and day(pos payments.ts) = '2026-06-12'; report upi_bills = count distinct of pos payments.bill_id, value_inr = sum of pos payments.amount_inr.
  first rows: [[527, 295393.53]]

- **sonnet**: refused by code: the ontology layer refused the plan (1226-06-12 is outside the records of 'pos-payments-june' (2026-06-01 to 2026-06-28)).
**Decision:** ______

### W03. Did the 22 June delivery really come in complete? The receipt says yes but I doubt it.
Checker: Receipts say complete, but other tables show otherwise: DC adjusted -16 cases 1KG and +16 cases 5KG (23/25 Jun), store count 26 Jun 5KG 63->0 and 1KG 106->263.

- **opus** (4 rows; columns grn_id, shipment_id, sscc, received_ts, asn_sku, sku_booked, asn_units, units_booked, receipt_method): From goods-receipt line records; keep rows where day(goods receipts.received_ts) = '2026-06-22'; report grn_id = goods receipts.grn_id, shipment_id = goods receipts.shipment_id, sscc = goods receipts.sscc, received_ts = goods receipts.received_ts, asn_sku = goods receipts.asn_sku, sku_booked = goods receipts.sku_booked, asn_units = goods receipts.asn_units, units_booked = goods
  first rows: [["GRN-260622", "SHP-260622", "029000010000010542", "2026-06-22T06:12", "ATTA-WW-1KG", "ATTA-WW-1KG", 90.0, 90.0, "pallet label (SSCC) scan against the shipping notice"], ["GRN-260622", "SHP-260622", "029000010000010542", "2026-06-22T06:12", "ATTA-WW-5KG", "ATTA-WW-5KG", 64.0, 64.0, "pallet label (S

- **sonnet** (4 rows; columns shipment_id, line, sku_booked, asn_sku, asn_units, units_booked, gap_units): From goods-receipt line records; keep rows where day(goods receipts.received_ts) = '2026-06-22'; report shipment_id = goods receipts.shipment_id, line = goods receipts.line, sku_booked = goods receipts.sku_booked, asn_sku = goods receipts.asn_sku, asn_units = goods receipts.asn_units, units_booked = goods receipts.units_booked, gap_units = goods receipts.units_booked - goods re
  first rows: [["SHP-260622", "1", "ATTA-WW-5KG", "ATTA-WW-5KG", 64.0, 64.0, 0.0], ["SHP-260622", "2", "ATTA-WW-1KG", "ATTA-WW-1KG", 90.0, 90.0, 0.0], ["SHP-260622", "3", "RICE-SM-5KG", "RICE-SM-5KG", 56.0, 56.0, 0.0]]
**Decision:** ______

### W04. how much lighter was the 22 June pallet than what the ASN claimed, in kg
Checker: Derivable with case_kg: 16 cases 5KG (20.3kg) vs 1KG cases (10.3kg) = about 160 kg lighter (README logistics Q4).

- **opus** (2 rows; columns sscc, shipment_id, cases, notice_kg, weight_check): From pallet records; inner-join shipment records on pallets.shipment_id = shipments.shipment_id; keep rows where day(shipments.arrived_ts) = '2026-06-22'; report sscc = pallets.sscc, shipment_id = pallets.shipment_id, cases = pallets.cases, notice_kg = pallets.notice_kg, weight_check = pallets.weight_check. / From shipping-notice line records; inner-join shipment records on shi
  first rows: [["029000010000010542", "SHP-260622", 39.0, 723.7, "not weighed"], ["029000010000010559", "SHP-260622", 5.0, 73.5, "not weighed"]]

- **sonnet**: refused by code: the schema layer refused the plan (a node must be an object).
**Decision:** ______

### W07. Why did ATTA-WW-5KG stop getting reordered in the second week? Book on hand looked fine.
Checker: Forecasts show orders stop when book_on_hand > reorder_point (e.g. 9-12 Jun book 78/56/55/55 vs ROP 39-40; 23-25 Jun book frozen at 63); mechanical reason is in records.

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says cause (why): no table records the reason or cause of an event [rule-5]

**Decision:** ______

### W09. how many 5 kg atta bags did we lose as lost sales in week of 8 June, give a range
Checker: README asks for an estimate; a range can be built from till/daily sales baseline vs the empty/zero-sale days.

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says absent_event (not_happen): nothing records a shopper who did not buy, a product not on the shelf, a payment not retried [rule-3]

**Decision:** ______

### W10. Which hours of the day was the 5kg atta shelf probably empty based on till lines?
Checker: Answerable by inference from till-line gaps (README retail Q1).

- **opus** (24 rows; columns date, first_sale, last_sale, lines, units): From till line records; keep rows where pos lines may.sku_scanned = 'ATTA-WW-5KG' and day(pos lines may.bill_ts) between 2026-06-01 and 2026-06-28; group by day(pos lines may.bill_ts); report date = day(pos lines may.bill_ts), first_sale = min of pos lines may.bill_ts, last_sale = max of pos lines may.bill_ts, lines = count of *, units = sum of pos lines may.qty; sorted by date
  first rows: [["2026-06-01", "2026-06-01T09:04", "2026-06-01T21:41", 30, 30.0], ["2026-06-02", "2026-06-02T07:15", "2026-06-02T21:30", 36, 36.0], ["2026-06-03", "2026-06-03T07:23", "2026-06-03T21:59", 22, 22.0]]

- **sonnet** (15 rows; columns hour, bills, units): From till line records; keep rows where pos lines may.sku_scanned = 'ATTA-WW-5KG'; group by hour(pos lines may.bill_ts); report hour = hour(pos lines may.bill_ts), bills = count distinct of pos lines may.bill_id, units = sum of pos lines may.qty; sorted by hour asc. / From shelf-audit row records; keep rows where shelf audits.sku = 'ATTA-WW-5KG'; report audit_ts = shelf audits.
  first rows: [[7, 22, 22.0], [8, 38, 38.0], [9, 45, 47.0]]
**Decision:** ______

### W11. Compare DC stock adjustments against store count adjustments for atta. Do the numbers cancel out?
Checker: Both tables exist: DC -16 cases 1KG/+16 cases 5KG vs store 5KG -63, 1KG +157 on 26 Jun; roughly mirror each other.

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says absent_event (not_happen): nothing records a shopper who did not buy, a product not on the shelf, a payment not retried [rule-3]

**Decision:** ______

### W14. Were the pick confirmations on SO-260621 or whichever order was for 22 June short against cases_ordered? Which lines?
Checker: SO-260621 (SHP-260622): all 4 lines confirmed = ordered, none short.

- **opus** (4 rows; columns order_id, shipment_id, arrived_ts, line, sku, slot, cases_ordered, cases_confirmed, short_by, confirmed_by): From pick confirmation records; inner-join shipment records on dc pick confirmations.shipment_id = shipments.shipment_id; keep rows where (dc pick confirmations.order_id = 'SO-260621' or day(shipments.arrived_ts) = '2026-06-22'); report order_id = dc pick confirmations.order_id, shipment_id = dc pick confirmations.shipment_id, arrived_ts = shipments.arrived_ts, line = dc pick c
  first rows: [["SO-260621", "SHP-260622", "2026-06-22T06:12", "1", "ATTA-WW-5KG", "A-07-03", 16.0, 16.0, 0.0, "slot label scan"], ["SO-260621", "SHP-260622", "2026-06-22T06:12", "2", "ATTA-WW-1KG", "A-07-04", 9.0, 9.0, 0.0, "slot label scan"], ["SO-260621", "SHP-260622", "2026-06-22T06:12", "3", "RICE-SM-5KG", "

- **sonnet**: refused by code: the ontology layer refused the plan (the question names day 22 of month 6 but no part of the plan covers that date).
**Decision:** ______

### W15. how many picks were confirmed by something other than slot label scan, and for which SKUs
Checker: All 70 pick lines confirmed by slot label scan; none other.

- **opus** (1 rows; columns confirmed_by, picks): From pick confirmation records; group by dc pick confirmations.confirmed_by; report confirmed_by = dc pick confirmations.confirmed_by, picks = count of *. / From pick confirmation records; keep rows where dc pick confirmations.confirmed_by != 'slot label scan'; group by dc pick confirmations.sku; report sku = dc pick confirmations.sku, picks = count of *.
  first rows: [["slot label scan", 70]]

- **sonnet** (0 rows; columns sku, picks): From pick confirmation records; keep rows where dc pick confirmations.confirmed_by != 'slot label scan'; group by dc pick confirmations.sku; report sku = dc pick confirmations.sku, picks = count of *; sorted by picks desc.
  first rows: []
**Decision:** ______

### W18. Which fresh deliveries had use_by less than 2 days after delivery, by route and SKU?
Checker: Computable: all milk use_by 1 day after delivery, curd and bread 3 days.

- **opus** (2 rows; columns route, sku, deliveries, units, min_days_to_use_by): From fresh-delivery row records; keep rows where days_between(day(fresh deliveries.delivery_ts), fresh deliveries.use_by) < 2; group by fresh deliveries.route, fresh deliveries.sku; report route = fresh deliveries.route, sku = fresh deliveries.sku, deliveries = count of *, units = sum of fresh deliveries.units, min_days_to_use_by = min of days_between(day(fresh deliveries.deliv
  first rows: [["R-07", "MILK-FC-500ML", 28, 3144.0, 1.0], ["R-07", "MILK-TONED-500ML", 28, 9004.0, 1.0]]

- **sonnet** (56 rows; columns route, sku, delivery_ts, use_by, days_to_use_by): From fresh-delivery row records; keep rows where days_between(fresh deliveries.delivery_ts, fresh deliveries.use_by) < 2; report route = fresh deliveries.route, sku = fresh deliveries.sku, delivery_ts = fresh deliveries.delivery_ts, use_by = fresh deliveries.use_by, days_to_use_by = days_between(fresh deliveries.delivery_ts, fresh deliveries.use_by); sorted by route asc, sku as
  first rows: [["R-07", "MILK-FC-500ML", "2026-06-01T05:30", "2026-06-02", 0.7708333334885538], ["R-07", "MILK-FC-500ML", "2026-06-02T05:30", "2026-06-03", 0.7708333334885538], ["R-07", "MILK-FC-500ML", "2026-06-03T05:30", "2026-06-04", 0.7708333334885538]]
**Decision:** ______

### W19. Compare forecast_units_per_day vs actual units sold for each DC SKU in June. Which SKU had the worst MAPE?
Checker: forecasts and daily-sales both exist for 7 DC SKUs; MAPE computable (5KG worst, ~142% excluding zero days).

- **opus** (7 rows; columns sku, days, forecast_units, units_sold, mean_abs_error, wape): From forecast row records; inner-join daily sales row records on forecasts.sku = daily sales.sku and forecasts.date = daily sales.date; inner-join product records on forecasts.sku = products.sku; keep rows where products.flow = 'DC'; group by forecasts.sku; report sku = forecasts.sku, days = count of *, forecast_units = sum of forecasts.forecast_units_per_day, units_sold = sum 
  first rows: [["ATTA-WW-5KG", 28, 637.32, 567.0, 10.437142857142858, 0.5154144620811287], ["SUGAR-1KG", 28, 512.4, 509.0, 5.840714285714285, 0.32129666011787816], ["DAL-TOOR-1KG", 28, 524.25, 539.0, 5.651071428571429, 0.2935621521335807]]

- **sonnet**: refused by code: the schema layer refused the plan (a node must be an object).
**Decision:** ______

### W20. forecast method says 28-day mean of recorded sales. Does that mean stockout days pulled the forecast down? Show it for atta 5kg.
Checker: Forecast vs daily sales for 5KG available; zero-sale days 12 and 24-26 Jun and forecast falling to ~19.6 are visible.

- **opus** (28 rows; columns date, forecast_units_per_day, method, book_on_hand, ordered_units): From forecast row records; keep rows where forecasts.sku = 'ATTA-WW-5KG'; report date = forecasts.date, forecast_units_per_day = forecasts.forecast_units_per_day, method = forecasts.method, book_on_hand = forecasts.book_on_hand, ordered_units = forecasts.ordered_units; sorted by date asc. / From daily sales row records; keep rows where daily sales.sku = 'ATTA-WW-5KG'; report da
  first rows: [["2026-06-01", 22.54, "28-day mean of recorded sales", 58.0, 0.0], ["2026-06-02", 22.82, "28-day mean of recorded sales", 22.0, 64.0], ["2026-06-03", 21.96, "28-day mean of recorded sales", 64.0, 0.0]]

- **sonnet** (8 rows; columns audit_ts, status): From forecast row records; inner-join daily sales row records on ? = ? and ? = ?; keep rows where forecasts.sku = 'ATTA-WW-5KG'; report date = forecasts.date, forecast_units_per_day = forecasts.forecast_units_per_day, units_sold = daily sales.units_sold, book_on_hand = forecasts.book_on_hand; sorted by date asc. / From shelf-audit row records; keep rows where shelf audits.sku =
  first rows: [["2026-06-02T11:00", "on shelf"], ["2026-06-05T11:00", "on shelf"], ["2026-06-09T11:00", "on shelf"]]
**Decision:** ______

### W21. What is the safety stock being used? Is sigma consistent with the reorder point for 1KG atta on 1 June?
Checker: ROP = ceil(forecast + 1.65*sigma) exactly on all 196 rows, so implied safety stock 1.65*sigma; 1KG 1 Jun 25.68+1.65*14.27=49.2 -> 50.

- **opus** (1 rows; columns forecast_units_per_day, sigma, reorder_point, order_up_to, book_on_hand, on_order, rop_minus_forecast, rop_minus_forecast_in_sigmas): From forecast row records; keep rows where forecasts.sku = 'ATTA-WW-1KG' and forecasts.date = '2026-06-01'; report forecast_units_per_day = forecasts.forecast_units_per_day, sigma = forecasts.sigma, reorder_point = forecasts.reorder_point, order_up_to = forecasts.order_up_to, book_on_hand = forecasts.book_on_hand, on_order = forecasts.on_order, rop_minus_forecast = forecasts.re
  first rows: [[25.68, 14.27, 50.0, 102.0, 65.0, 0.0, 24.32, 1.7042747021723896]]

- **sonnet** (1 rows; columns date, sigma, reorder_point, forecast_units_per_day, order_up_to, on_order, book_on_hand): From forecast row records; keep rows where forecasts.sku = 'ATTA-WW-1KG' and forecasts.date = '2026-06-01'; report date = forecasts.date, sigma = forecasts.sigma, reorder_point = forecasts.reorder_point, forecast_units_per_day = forecasts.forecast_units_per_day, order_up_to = forecasts.order_up_to, on_order = forecasts.on_order, book_on_hand = forecasts.book_on_hand.
  first rows: [["2026-06-01", 14.27, 50.0, 25.68, 102.0, 0.0, 65.0]]
**Decision:** ______

### W23. Orders with reason other than auto in June — who raised them and why?
Checker: All 68 order lines have reason auto; answer is none (who not recorded).

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Decision:** ______

### W24. What is the lead time from order creation to goods receipt per order, avg and max?
Checker: Joinable via order_id->notice->receipt: avg ~8.4h, max 10.35h.

- **opus** (24 rows; columns order_id, created, first_receipt, last_receipt, lead_hours): From store order line records; inner-join shipping-notice line records on store orders.order_id = shipping notice lines.order_id and store orders.sku = shipping notice lines.sku; inner-join goods-receipt line records on shipping notice lines.shipment_id = goods receipts.shipment_id and shipping notice lines.sscc = goods receipts.sscc and shipping notice lines.sku = goods receip
  first rows: [["SO-260610", "2026-06-10T22:00", "2026-06-11T08:21", "2026-06-11T08:21", 10.350000008940697], ["SO-260614", "2026-06-14T22:00", "2026-06-15T08:08", "2026-06-15T08:08", 10.133333332836628], ["SO-260619", "2026-06-19T22:00", "2026-06-20T06:22", "2026-06-20T06:22", 8.366666670888662]]

- **sonnet**: refused by code: the schema layer refused the plan (a node must be an object).
**Decision:** ______

### W25. Did any order get fewer cases delivered than ordered, comparing store-orders to receipts, and what was the shortfall in rupees at cost?
Checker: Two short lines: SO-260610 DAL 1 case (Rs1460 at cost), SO-260612 SUGAR 2 cases (Rs840); total Rs2300.

- **opus** (2 rows; columns order_id, sku, cases_ordered, units_ordered, asn_units, units_booked, shortfall_units, shortfall_inr_at_cost): From store order line records; inner-join shipping-notice line records on store orders.order_id = shipping notice lines.order_id and store orders.sku = shipping notice lines.sku; inner-join goods-receipt line records on shipping notice lines.shipment_id = goods receipts.shipment_id and shipping notice lines.sscc = goods receipts.sscc and shipping notice lines.sku = goods receip
  first rows: [["SO-260610", "DAL-TOOR-1KG", 4.0, 40.0, 30.0, 30.0, 10.0, 1460.0], ["SO-260612", "SUGAR-1KG", 6.0, 60.0, 40.0, 40.0, 20.0, 840.0]]

- **sonnet** (0 rows; columns shipment_id, sku_booked, asn_units, units_booked, short_units): From store order line records; inner-join shipping-notice line records on ? = ? and ? = ?; inner-join product records on ? = ?; keep rows where shipping notice lines.cases < store orders.cases; report order_id = store orders.order_id, sku = store orders.sku, cases_ordered = store orders.cases, cases_on_notice = shipping notice lines.cases, short_cases = store orders.cases - shi
  first rows: []
**Decision:** ______

### W27. Is the store's book stock reliable? How many SKU-days differ between inventory book and the last count?
Checker: Book vs counts comparable at count timestamps (1, 26, 28 Jun).

- **opus** (2 rows; columns trigger, counts, skus, total_adjustment, total_abs_adjustment): From stock count records; group by stock counts.trigger; report trigger = stock counts.trigger, counts = count of *, skus = count distinct of stock counts.sku, total_adjustment = sum of stock counts.adjustment, total_abs_adjustment = sum of abs(stock counts.adjustment). / From stock count records; keep rows where stock counts.adjustment != 0; report sku_days_book_differed = cou
  first rows: [["manager request after complaints", 3, 3, 93.0, 221.0], ["scheduled full count", 22, 11, -55.0, 185.0]]

- **sonnet** (1 rows; columns counts_total): From stock count records; inner-join book-stock row records on ? = ? and day(stock counts.count_ts) = inventory book.date; keep rows where inventory book.book_on_hand_close != stock counts.counted; report sku_days_differ = count of *. / From stock count records; report counts_total = count of *.
  first rows: [[25]]
**Decision:** ______

### W32. which GTIN got scanned at the till that doesn't match its SKU? i.e. gtin_scanned vs sku_scanned mismatches
Checker: Answerable: 0 mismatches between gtin_scanned and sku gtin.

- **opus** (0 rows; columns sku_scanned, gtin_scanned, product_gtin, lines, first_seen, last_seen): From till line records; inner-join product records on pos lines may.sku_scanned = products.sku; keep rows where pos lines may.gtin_scanned != products.gtin; group by pos lines may.sku_scanned, pos lines may.gtin_scanned, products.gtin; report sku_scanned = pos lines may.sku_scanned, gtin_scanned = pos lines may.gtin_scanned, product_gtin = products.gtin, lines = count of *, fir
  first rows: []

- **sonnet**: refused by code: the schema layer refused the plan (a node must be an object).
**Decision:** ______

### W36. For each Monday in June, what was the milk delivered vs milk sold, and what's the leftover rate?
Checker: fresh-deliveries and daily-sales both exist; delivered minus sold computable per Monday.

- **opus**: refused by code: the ontology layer refused the plan (2026-06-01, 2026-06-08, 2026-06-15, 2026-06-22, 2026-06-29 is outside the records of 'fresh-deliveries-june' (2026-06-01 to 2026-06-28)).

- **sonnet** (4 rows; columns date, delivered_units): From fresh-delivery row records; keep rows where fresh deliveries.sku in ['MILK-FC-500ML', 'MILK-TONED-500ML'] and day(fresh deliveries.delivery_ts) in ['2026-06-01', '2026-06-08', '2026-06-15', '2026-06-22']; group by day(fresh deliveries.delivery_ts); report date = day(fresh deliveries.delivery_ts), delivered_units = sum of fresh deliveries.units; sorted by date asc. / From d
  first rows: [["2026-06-01", 424.0], ["2026-06-08", 424.0], ["2026-06-15", 424.0]]
**Decision:** ______

### W37. I think the SSCC on the 22 June pallet was duplicated. Can you confirm from the receipts?
Checker: Answerable: no duplicate SSCC in pallets or receipts.

- **opus** (2 rows; columns sscc, receipt_lines, grns, shipments): From goods-receipt line records; keep rows where day(goods receipts.received_ts) = '2026-06-22'; group by goods receipts.sscc; report sscc = goods receipts.sscc, receipt_lines = count of *, grns = count distinct of goods receipts.grn_id, shipments = count distinct of goods receipts.shipment_id. / From goods-receipt line records; group by goods receipts.sscc; keep groups where (
  first rows: [["029000010000010542", 3, 1, 1], ["029000010000010559", 1, 1, 1]]

- **sonnet** (22 rows; columns sscc, lines, first_received, last_received): From goods-receipt line records; group by goods receipts.sscc; keep groups where count of * > 1; report sscc = goods receipts.sscc, lines = count of *, first_received = min of goods receipts.received_ts, last_received = max of goods receipts.received_ts. / From pallet records; group by pallets.sscc; keep groups where count of * > 1; report sscc = pallets.sscc, rows = count of *
  first rows: [["029000010000010320", 2, "2026-06-01T06:20", "2026-06-01T06:20"], ["029000010000010344", 2, "2026-06-03T06:16", "2026-06-03T06:16"], ["029000010000010351", 3, "2026-06-03T06:16", "2026-06-03T06:16"]]
**Decision:** ______

### W38. What caused the shortfall: supplier short-ship, warehouse short pick, or a receiving error? Give evidence and confidence.
Checker: Evidence exists: DC adjustment labelled short pick: slot count variance, picks confirmed by slot label scan only, receipts copy notice; cause can be argued with confidence level.

- Refused by the knowledge layer (your design: who, why, not recorded) or not shown in the pack. Reply: Sorry, I'm not in a position to answer this from Store 014's records: the knowledge layer says cause (why): no table records the reason or cause of an event [rule-5]; person_identity (who): no table identifies a customer, cashier, supplier, driver or household

**Decision:** ______

### W39. Which SKU slots at DC are adjacent to A-07-03 and were they also adjusted?
Checker: products.csv slots A-07-03/04/05; A-07-04 adjusted -16 cases, A-07-05 not adjusted by DC.

- **opus** (11 rows; columns sku, name, dc_slot, flow): From product records; report sku = products.sku, name = products.name, dc_slot = products.dc_slot, flow = products.flow; sorted by dc_slot asc. / From warehouse (DC) stock adjustment records; report adjusted_ts = dc stock adjustments.adjusted_ts, slot = dc stock adjustments.slot, sku = dc stock adjustments.sku, units = dc stock adjustments.units, reason = dc stock adjustments.r
  first rows: [["BREAD-WHITE-400G", "White bread 400 g", null, "DSD"], ["CURD-500G", "Curd 500 g pouch", null, "DSD"], ["MILK-FC-500ML", "Full cream milk 500 ml pouch", null, "DSD"]]

- **sonnet** (2 rows; columns slot, sku, adjusted_ts, reason, cases, units): From warehouse (DC) stock adjustment records; report slot = dc stock adjustments.slot, sku = dc stock adjustments.sku, adjusted_ts = dc stock adjustments.adjusted_ts, reason = dc stock adjustments.reason, cases = dc stock adjustments.cases, units = dc stock adjustments.units; sorted by slot asc. / From product records; report sku = products.sku, dc_slot = products.dc_slot, name
  first rows: [["A-07-03", "ATTA-WW-5KG", "2026-06-25T10:00", "cycle count variance", 16.0, 64.0], ["A-07-04", "ATTA-WW-1KG", "2026-06-23T14:20", "short pick: slot count variance", -16.0, -160.0]]
**Decision:** ______

### W43. how many UPI payments failed on the 20th between 2 and 3 pm and did any of them cause double charges affecting stock?
Checker: Answerable from pos-payments on 20 June 14:00-15:00 (1 UPI declined in window); double charges are not stock-related.

- **opus** (2 rows; columns till_status, attempts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.ts >= '2026-06-20T14:00' and pos payments.ts < '2026-06-20T15:00'; group by pos payments.till_status; report till_status = pos payments.till_status, attempts = count of *. / From UPI service provider's transaction records; left-join payment attempt records on psp upi report.rrn = pos paym
  first rows: [["approved", 23], ["declined", 1]]

- **sonnet** (1 rows; columns failed_upi_attempts): From payment attempt records; keep rows where pos payments.tender = 'UPI' and pos payments.till_status in ['failed', 'failed: no response'] and day(pos payments.ts) = '2026-06-20' and hour(pos payments.ts) = 14; report failed_upi_attempts = count of *. / From UPI service provider's transaction records; left-join payment attempt records on ? = ?; keep rows where psp upi report.s
  first rows: [[0]]
**Decision:** ______

### W44. Any shipments dispatched late (after 04:30) even if they still arrived within slot?
Checker: All 25 shipments dispatched 04:30; none late.

- **opus** (0 rows; columns shipment_id, vehicle, dispatched_ts, slot_start, slot_end, arrived_ts, hours_after_slot_end): From shipment records; keep rows where hours_between(day(shipments.dispatched_ts), shipments.dispatched_ts) > 4.5; report shipment_id = shipments.shipment_id, vehicle = shipments.vehicle, dispatched_ts = shipments.dispatched_ts, slot_start = shipments.slot_start, slot_end = shipments.slot_end, arrived_ts = shipments.arrived_ts, hours_after_slot_end = hours_between(shipments.slo
  first rows: []

- **sonnet** (25 rows; columns shipment_id, dispatched_ts, slot_start, slot_end, arrived_ts): From shipment records; keep rows where hour(shipments.dispatched_ts) >= 4; report shipment_id = shipments.shipment_id, dispatched_ts = shipments.dispatched_ts, slot_start = shipments.slot_start, slot_end = shipments.slot_end, arrived_ts = shipments.arrived_ts; sorted by dispatched_ts asc.
  first rows: [["SHP-260601", "2026-06-01T04:30", "2026-06-01T06:00", "2026-06-01T06:30", "2026-06-01T06:20"], ["SHP-260602", "2026-06-02T04:30", "2026-06-02T06:00", "2026-06-02T06:30", "2026-06-02T06:00"], ["SHP-260603", "2026-06-03T04:30", "2026-06-03T06:00", "2026-06-03T06:30", "2026-06-03T06:16"]]
**Decision:** ______

## Part B. Answered, but the checker says partly right, wrong or not needed (14)

### M07. how many bags of 5kg atta did we lose in the week of 8 June
Checker verdict: **partly_right**. Components verified (sales 88, forecast 167.46, empty audit 12 Jun, 1 write-off) but no lost-bags figure stated and forecast stand-in not caveated in output

Reply given:

> Part 1: answered from the schema layer. (Plan covers: Recorded daily sales of atta 5 kg in the week of 8 June (8-14 June); lost bags are not recorded.)
> 7 rows (columns: date, units_sold):
>   2026-06-08 | 9.0
>   2026-06-09 | 11.0
>   2026-06-10 | 22.0
>   2026-06-11 | 1.0
>   2026-06-12 | 0.0
>   2026-06-13 | 22.0
>   2026-06-14 | 23.0
>   How it was found: From daily sales row records; keep rows where daily sales.sku = 'ATTA-WW-5KG' and daily sales.date between 2026-06-08 and 2026-06-14; group by daily sales.date; report date = daily sales.date, units_sold = sum of daily sales.units_sold; sorted by date asc.
> Part 2: answered from the schema layer. (Plan covers: Labelled stand-in for demand in 8-14 June: summed daily forecast for atta 5 kg (a mean of recorded sales, not demand); lost sales estimate = forecast minus recorded sales.)
> forecast_units = 167.46
>   How it was found: From forecast row records; 

**Decision:** ______

### M09. is milk wastage higher than bread wastage?
Checker verdict: **partly_right**. Milk write-offs 198/296 and deliveries correct, but bread has 0 write-offs and its row is absent, so comparison is never stated

Reply given:

> Part 1: answered from the schema layer. (Plan covers: June write-offs (wastage) of the two milk pouches and white bread, per product.)
> 2 rows (columns: sku, units_written_off):
>   MILK-FC-500ML | 198.0
>   MILK-TONED-500ML | 296.0
>   How it was found: From write-off records; keep rows where write offs.sku in ['MILK-FC-500ML', 'MILK-TONED-500ML', 'BREAD-WHITE-400G']; group by write offs.sku; report sku = write offs.sku, units_written_off = sum of write offs.units.
> Part 2: answered from the schema layer. (Plan covers: June fresh deliveries of the same products, so wastage can be compared as a share of units delivered (written off / delivered).)
> 3 rows (columns: sku, units_delivered):
>   BREAD-WHITE-400G | 1708.0
>   MILK-FC-500ML | 3144.0
>   MILK-TONED-500ML | 9004.0
>   How it was found: From fresh-delivery row records; keep rows where fresh deliveries.sku in ['MILK-FC-500ML', 'MILK-TONED-500ML', '

**Decision:** ______

### M23. Which day of the week sells the most milk?
Checker verdict: **partly_right**. Daily milk units correct but never aggregated by weekday; question (which weekday) not answered. Saturday avg 498 highest, Sunday 449

Reply given:

> answered from the schema layer. (Plan covers: Daily June milk units (both pouches) per date; weekday follows from the date (1 June 2026 is a Monday), to compare days of the week.)
> 28 rows (columns: date, units_sold):
>   2026-06-01 | 364.0
>   2026-06-02 | 518.0
>   2026-06-03 | 394.0
>   2026-06-04 | 298.0
>   2026-06-05 | 391.0
>   2026-06-06 | 491.0
>   2026-06-07 | 366.0
>   2026-06-08 | 410.0
>   2026-06-09 | 547.0
>   2026-06-10 | 367.0
>   2026-06-11 | 416.0
>   2026-06-12 | 331.0
>   2026-06-13 | 457.0
>   2026-06-14 | 365.0
>   2026-06-15 | 387.0
>   2026-06-16 | 374.0
>   2026-06-17 | 445.0
>   2026-06-18 | 305.0
>   2026-06-19 | 440.0
>   2026-06-20 | 614.0
>   2026-06-21 | 453.0
>   2026-06-22 | 416.0
>   2026-06-23 | 380.0
>   2026-06-24 | 442.0
>   2026-06-25 | 291.0
>   2026-06-26 | 261.0
>   2026-06-27 | 431.0
>   2026-06-28 | 611.0
>   How it was found: From daily sales row records; keep rows where daily sales.sku in ['MILK-FC-

**Decision:** ______

### P10. UPI success rate by day, worst 3 days
Checker verdict: **partly_right**. raw per-day attempts/approved correct but no rates or worst-3 given; actual worst: 20 Jun 91.4%, 8 Jun 93.97%, 10 Jun 94.2%

Reply given:

> Part 1: answered from the schema layer. (Plan covers: All UPI till attempts per June day: the denominator of the daily UPI success rate (approved / all UPI attempts).)
> 28 rows (columns: day, upi_attempts):
>   2026-06-01 | 812
>   2026-06-02 | 711
>   2026-06-03 | 638
>   2026-06-04 | 625
>   2026-06-05 | 631
>   2026-06-06 | 875
>   2026-06-07 | 606
>   2026-06-08 | 514
>   2026-06-09 | 496
>   2026-06-10 | 755
>   2026-06-11 | 616
>   2026-06-12 | 546
>   2026-06-13 | 618
>   2026-06-14 | 933
>   2026-06-15 | 585
>   2026-06-16 | 666
>   2026-06-17 | 551
>   2026-06-18 | 791
>   2026-06-19 | 867
>   2026-06-20 | 653
>   2026-06-21 | 697
>   2026-06-22 | 758
>   2026-06-23 | 655
>   2026-06-24 | 643
>   2026-06-25 | 603
>   2026-06-26 | 868
>   2026-06-27 | 629
>   2026-06-28 | 824
>   How it was found: From payment attempt records; keep rows where pos payments.tender = 'UPI' and day(pos payments.ts) between 2026-06-01 and 2026-06-30; group by

**Decision:** ______

### P14. Break down tender mix between 8am and 10am on weekdays vs weekends
Checker verdict: **partly_right**. weekend 8-10am figures correct (UPI 850/533279.41, cash 334, card 177) but weekday half refused so no comparison

Reply given:

> Part 1: not answered: the ontology layer refused the plan (2026-06-01, 2026-06-02, 2026-06-03, 2026-06-04, 2026-06-05, 2026-06-08, 2026-06-09, 2026-06-10, 2026-06-11, 2026-06-12, 2026-06-15, 2026-06-16, 2026-06-17, 2026-06-18, 2026-06-19, 2026-06-22, 2026-06-23, 2026-06-24, 2026-06-25, 2026-06-26, 2026-06-29, 2026-06-30 is outside the records of 'pos-payments-june' (2026-06-01 to 2026-06-28)).
> Part 2: answered from the schema layer. (Plan covers: Approved payments between 08:00 and 10:00 on June weekends (Sat-Sun) (calendar days listed), count and value by tender.)
> 3 rows (columns: tender, payments, value_inr):
>   UPI | 850 | 533279.41
>   cash | 334 | 204980.1
>   card | 177 | 111387.63
>   How it was found: From payment attempt records; keep rows where pos payments.till_status = 'approved' and day(pos payments.ts) in ['2026-06-06', '2026-06-07', '2026-06-13', '2026-06-14', '2026-06-20', '2026

**Decision:** ______

### P30. settlement credits count vs number of PSP success rows per day - any days off by more than 2?
Checker verdict: **partly_right**. both daily series correct; settlement day D matches PSP successes of D-1 exactly (max diff 0), but no verdict given and same-day lining shows offsets

Reply given:

> Part 1: answered from the schema layer. (Plan covers: upi_credits per June settlement date, to line up by day against provider successes.)
> 29 rows (columns: settlement_date, upi_credits):
>   2026-06-02 | 789.0
>   2026-06-03 | 686.0
>   2026-06-04 | 624.0
>   2026-06-05 | 606.0
>   2026-06-06 | 610.0
>   2026-06-07 | 842.0
>   2026-06-08 | 574.0
>   2026-06-09 | 485.0
>   2026-06-10 | 475.0
>   2026-06-11 | 711.0
>   2026-06-12 | 590.0
>   2026-06-13 | 527.0
>   2026-06-14 | 587.0
>   2026-06-15 | 906.0
>   2026-06-16 | 564.0
>   2026-06-17 | 637.0
>   2026-06-18 | 535.0
>   2026-06-19 | 764.0
>   2026-06-20 | 824.0
>   2026-06-21 | 607.0
>   2026-06-22 | 670.0
>   2026-06-23 | 735.0
>   2026-06-24 | 630.0
>   2026-06-25 | 613.0
>   2026-06-26 | 586.0
>   2026-06-27 | 844.0
>   2026-06-28 | 609.0
>   2026-06-29 | 780.0
>   2026-06-30 | 0.0
>   How it was found: From UPI settlement records; keep rows where upi settlements.settlement_date between 

**Decision:** ______

### P34. What percentage of 'charged twice' complaints were refunded within 3 days?
Checker verdict: **partly_right**. only 1 of 23 within 3 days is correct on debit-to-refund clock; no percentage, part 3 failed; from complaint date 16 of 23 within 3 days

Reply given:

> Part 1: answered from the schema layer. (Plan covers: All June complaints of kind 'charged twice' (denominator).)
> complaints = 23
>   How it was found: From complaint records; keep rows where customer complaints.kind = 'charged twice'; report complaints = count of *.
> Part 2: answered from the semantic layer. (Plan covers: 'Charged twice' complaints whose refund completed within 3 days of the extra debit (refund wait clock from the provider's status_ts, not the complaint).)
> refunded_within_3_days = 1
>   How it was found: From complaint records; inner-join UPI refund records on customer complaints.rrn = upi refunds.rrn; inner-join UPI service provider's transaction records on customer complaints.rrn = psp upi report.rrn; keep rows where customer complaints.kind = 'charged twice' and psp upi report.status_ts < upi refunds.completed_ts and days_between(psp upi report.status_ts, upi refunds.comp

**Decision:** ______

### P40. UPI refunds June: count, total, median wait in hours, max wait.
Checker verdict: **partly_right**. count 23, total 11301.86, max 187.17h (from debit) correct; median not stated (is 116.63h); avg given instead

Reply given:

> Part 1: answered from the semantic layer. (Plan covers: June UPI refunds: count, total, average and maximum refund wait in hours from the extra debit (provider status_ts) to completed_ts.)
> refunds = 23; total_inr = 11301.86; avg_wait_hours = 123.88242753611311; max_wait_hours = 187.16888889670372
>   How it was found: From UPI refund records; left-join UPI service provider's transaction records on upi refunds.rrn = psp upi report.rrn; keep rows where (day(upi refunds.requested_ts) between 2026-06-01 and 2026-06-30 or day(upi refunds.completed_ts) between 2026-06-01 and 2026-06-30); report refunds = count of *, total_inr = sum of upi refunds.amount_inr, avg_wait_hours = avg of hours_between(psp upi report.status_ts, upi refunds.completed_ts), max_wait_hours = max of hours_between(psp upi report.status_ts, upi refunds.completed_ts).
> Part 2: answered from the semantic layer. (Plan covers: Eac

**Decision:** ______

### W01. What was June OTIF for Store 014? Per delivery and per order line, and why would they differ.
Checker verdict: **partly_right**. Components verified (2 late: 260611, 260615; 2 short: 260611, 260613; notice 686 of 689 ordered cases; 6 late lines/51 cases) but no OTIF figure given (per delivery 22/25=88%, per line 63/70=90%) and no explanation of why they differ; also misses that 22 June is silently short.

Reply given:

> Part 1: answered from the semantic layer. (Plan covers: OTIF per delivery, on-time part: each June truck's arrival against its slot (on time = arrived_ts between slot_start and slot_end).)
> 25 rows (columns: shipment_id, slot_start, slot_end, arrived_ts, hours_after_slot_end):
>   SHP-260601 | 2026-06-01T06:00 | 2026-06-01T06:30 | 2026-06-01T06:20 | -0.1666666679084301
>   SHP-260602 | 2026-06-02T06:00 | 2026-06-02T06:30 | 2026-06-02T06:00 | -0.5000000037252903
>   SHP-260603 | 2026-06-03T06:00 | 2026-06-03T06:30 | 2026-06-03T06:16 | -0.23333334177732468
>   SHP-260604 | 2026-06-04T06:00 | 2026-06-04T06:30 | 2026-06-04T06:00 | -0.5000000037252903
>   SHP-260605 | 2026-06-05T06:00 | 2026-06-05T06:30 | 2026-06-05T06:21 | -0.15000000223517418
>   SHP-260606 | 2026-06-06T06:00 | 2026-06-06T06:30 | 2026-06-06T06:12 | -0.30000000447034836
>   SHP-260607 | 2026-06-07T06:00 | 2026-06-07T06:30 | 2026-06-07T06:1

**Decision:** ______

### W26. Show me stock count adjustments bigger than 5 units in absolute terms, with trigger.
Checker verdict: **wrongly_refused**. Answerable: 7 count adjustments with abs>5 (milk 1 & 28 Jun, 5KG -63, 1KG +157, OIL -8).

Reply given:

> answered from the schema layer. (Plan covers: Store stock counts whose adjustment is more than 5 packs either way, with trigger.)
> 7 rows (columns: count_ts, sku, book_before, counted, adjustment, trigger):
>   2026-06-01T05:45 | MILK-FC-500ML | 94.0 | 109.0 | 15.0 | scheduled full count
>   2026-06-01T05:45 | MILK-TONED-500ML | 377.0 | 351.0 | -26.0 | scheduled full count
>   2026-06-26T09:00 | ATTA-WW-1KG | 106.0 | 263.0 | 157.0 | manager request after complaints
>   2026-06-26T09:00 | ATTA-WW-5KG | 63.0 | 0.0 | -63.0 | manager request after complaints
>   2026-06-28T22:30 | MILK-FC-500ML | 30.0 | 78.0 | 48.0 | scheduled full count
>   2026-06-28T22:30 | MILK-TONED-500ML | 95.0 | 40.0 | -55.0 | scheduled full count
>   2026-06-28T22:30 | OIL-SUN-1L | 20.0 | 12.0 | -8.0 | scheduled full count
>   How it was found: From stock count records; keep rows where (stock counts.adjustment > 5 or stock counts.adj

**Decision:** ______

### W35. was sales on 14 june unusual compared with other sundays for milk??
Checker verdict: **partly_right**. Data verified (Jun Sundays 366/365/453/611; May 378/534/515/427) but no totals or verdict; 14 June is not unusual.

Reply given:

> Part 1: answered from the schema layer. (Plan covers: Milk sales on the June Sundays (7, 14, 21, 28 June), to compare 14 June with the others.)
> 8 rows (columns: date, sku, units_sold, revenue_inr):
>   2026-06-07 | MILK-FC-500ML | 101.0 | 3434.0
>   2026-06-07 | MILK-TONED-500ML | 265.0 | 6890.0
>   2026-06-14 | MILK-FC-500ML | 90.0 | 3060.0
>   2026-06-14 | MILK-TONED-500ML | 275.0 | 7150.0
>   2026-06-21 | MILK-FC-500ML | 76.0 | 2584.0
>   2026-06-21 | MILK-TONED-500ML | 377.0 | 9802.0
>   2026-06-28 | MILK-FC-500ML | 97.0 | 3298.0
>   2026-06-28 | MILK-TONED-500ML | 514.0 | 13364.0
>   How it was found: From daily sales row records; keep rows where daily sales.sku in ['MILK-FC-500ML', 'MILK-TONED-500ML'] and daily sales.date in ['2026-06-07', '2026-06-14', '2026-06-21', '2026-06-28']; report date = daily sales.date, sku = daily sales.sku, units_sold = daily sales.units_sold, revenue_inr = daily sales.r

**Decision:** ______

### W40. Total cases received vs total cases ordered by SKU for June, sorted by gap descending
Checker verdict: **wrong**. Ordered (1-27 Jun orders) compared with received incl. SO-260531 delivered 1 Jun, so 5KG shows 165 received vs 152 ordered; no gap computed. Matched by order: only DAL -1 case and SUGAR -2 cases short.

Reply given:

> Part 1: answered from the schema layer. (Plan covers: Cases ordered per SKU on June store orders (orders cover 1 to 27 June).)
> 7 rows (columns: sku, cases_ordered):
>   ATTA-WW-10KG | 143.0
>   ATTA-WW-1KG | 75.0
>   ATTA-WW-5KG | 152.0
>   DAL-TOOR-1KG | 50.0
>   OIL-SUN-1L | 69.0
>   RICE-SM-5KG | 149.0
>   SUGAR-1KG | 51.0
>   How it was found: From store order line records; group by store orders.sku; report sku = store orders.sku, cases_ordered = sum of store orders.cases; sorted by sku asc.
> Part 2: answered from the semantic layer. (Plan covers: Cases received per SKU in June (units booked divided by units per case); the gap per SKU is cases ordered minus cases received, sorted largest first from the two plans.)
> 7 rows (columns: sku, units_booked, cases_received):
>   ATTA-WW-10KG | 286.0 | 143.0
>   ATTA-WW-1KG | 750.0 | 75.0
>   ATTA-WW-5KG | 660.0 | 165.0
>   DAL-TOOR-1KG | 540.0 | 54.0
>   OIL-SUN-1L | 6

**Decision:** ______

### W42. what percent of the shelf audits showed anything other than 'on shelf', by SKU and by weekday?
Checker verdict: **partly_right**. Counts correct (3 of 88 not on shelf = 3.4%; 5KG 2/8, sugar 1/8) but no percentages and weekday split given only by date (Tuesdays 0, Fridays 3).

Reply given:

> Part 1: answered from the schema layer. (Plan covers: Shelf audits per SKU by status (on-shelf availability definition); the share not 'on shelf' is the complement.)
> 13 rows (columns: sku, status, audits):
>   ATTA-WW-10KG | on shelf | 8
>   ATTA-WW-1KG | on shelf | 8
>   ATTA-WW-5KG | empty | 2
>   ATTA-WW-5KG | on shelf | 6
>   BREAD-WHITE-400G | on shelf | 8
>   CURD-500G | on shelf | 8
>   DAL-TOOR-1KG | on shelf | 8
>   MILK-FC-500ML | on shelf | 8
>   MILK-TONED-500ML | on shelf | 8
>   OIL-SUN-1L | on shelf | 8
>   RICE-SM-5KG | on shelf | 8
>   SUGAR-1KG | empty | 1
>   SUGAR-1KG | on shelf | 7
>   How it was found: From shelf-audit row records; group by shelf audits.sku, shelf audits.status; report sku = shelf audits.sku, status = shelf audits.status, audits = count of *; sorted by sku asc.
> Part 2: answered from the schema layer. (Plan covers: Shelf audits per audit date by status; audits run on Tuesdays a

**Decision:** ______

### W45. Show weight per case for each SKU vs notice_kg/cases per pallet and flag pallets where implied weight is off by more than 2%.
Checker verdict: **partly_right**. Case weights correct (but only per product; no per-pallet comparison) and the 2% flag part is not answered (part 1 refused by ontology).

Reply given:

> Part 1: not answered: the ontology layer refused the plan (each row of products can match several earlier rows, so sum over products would count rows more than once).
> Part 2: answered from the schema layer. (Plan covers: Weight per case for each SKU from products (case_kg includes packaging).)
> 11 rows (columns: sku, case_units, case_kg, pack):
>   ATTA-WW-10KG | 2.0 | 20.3 | 10 kg
>   ATTA-WW-1KG | 10.0 | 10.3 | 1 kg
>   ATTA-WW-5KG | 4.0 | 20.3 | 5 kg
>   BREAD-WHITE-400G | 12.0 |  | 400 g
>   CURD-500G | 24.0 |  | 500 g
>   DAL-TOOR-1KG | 10.0 | 10.3 | 1 kg
>   MILK-FC-500ML | 24.0 |  | 500 ml
>   MILK-TONED-500ML | 24.0 |  | 500 ml
>   OIL-SUN-1L | 10.0 | 9.5 | 1 L
>   RICE-SM-5KG | 4.0 | 20.3 | 5 kg
>   SUGAR-1KG | 10.0 | 10.3 | 1 kg
>   How it was found: From product records; report sku = products.sku, case_units = products.case_units, case_kg = products.case_kg, pack = products.pack.

**Decision:** ______

## Part C. Conversation turns not fully right (14)
C08-1 and C10-4 were fixed in code on 6 Dec; C05-4 is not fixed.

- **C01 turn 2**: wrongly_refused. 20 June debits: 9 refunds, median ~4.9d computable
  **Decision:** ______
- **C01 turn 3**: partly_right. no working shown though figure reproducible
  **Decision:** ______
- **C02 turn 3**: wrongly_refused. 3 unrefunded at month end (2 on 8 Jun, 1 on 20 Jun) are in records
  **Decision:** ______
- **C04 turn 2**: partly_right. 63/70 and 23/25 verified but no explanation of why they differ
  **Decision:** ______
- **C04 turn 4**: partly_right. tare 22kg all pallets correct but no actual weight exists (not weighed); did not answer or say so plainly
  **Decision:** ______
- **C05 turn 2**: partly_right. returns shortages of 10 and 12 June, not 22 June; missed 23/25 Jun DC adjustments and 26 Jun count
  **Decision:** ______
- **C05 turn 3**: partly_right. join agreement table, not a direct answer on confidence
  **Decision:** ______
- **C05 turn 4**: wrong. 3 cases are 10/12 June orders, presented as missing cases of 22 June
  **Decision:** ______
- **C07 turn 3**: wrongly_refused. lost-sales estimate possible from till lines/sales (README task)
  **Decision:** ______
- **C08 turn 1**: wrong. WMAPE 28.9 is all-SKU; atta 5kg is 51.5%; forecast_vs_sales figures verified
  **Decision:** ______
- **C08 turn 2**: partly_right. 160.83/172/-6.5% verified but net bias, not accuracy
  **Decision:** ______
- **C09 turn 2**: wrongly_refused. excl 20 June success 96.13% computable
  **Decision:** ______
- **C10 turn 3**: wrongly_refused. unrefunded bills/rrns listable (3)
  **Decision:** ______
- **C10 turn 4**: wrong. 13/23 within 5d of debit, max 7.8, 3 never refunded; implies only wording fix
  **Decision:** ______
