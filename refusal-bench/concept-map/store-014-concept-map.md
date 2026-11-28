# Store 014: concept to table to metric map

How the four information layers fit together. Each business concept from the ontology is tied to the tables and columns that hold it (data model), the metrics that use it (semantic layer), the rules that govern it (ontology) and, where nothing records it, the knowledge-layer stand-in.

- **Concepts:** 18 recorded, 2 not recorded (demand, lost sale)
- **Tables covered:** 21 of 21
- **Metrics covered:** 56 of 56
- Checked by `concept_map.py`: every table, column and metric named here exists in the data model and semantic layer.

## The stack

| Layer | What it holds | File |
|---|---|---|
| Data model | Tables, columns, keys, links | `store-014-data-model.md` |
| Semantic layer | KPIs and calculated metrics | `store-014-semantic-layer.md` |
| Ontology | Concepts, typed links, 12 rules, observe or copy, and this map as its bindings (`store-014-bindings.ttl`) | `public/data/ontology/store-014.ttl`, `store-014-data.ttl`, `store-014-bindings.ttl` |
| Knowledge | What is not recorded, and the stand-in | registry in the planner instructions; last section of the semantic layer |
| This map (a section of the ontology layer) | Binds each concept to its tables, columns, rules and metrics | `store-014-concept-map.md` |

## Concepts

| Concept | Meaning | Tables and columns | Basis | Rules | Metrics |
|---|---|---|---|---|---|
| product | A product sold in the store | `products`: sku, gtin, name, pack, flow, price_inr, cost_inr | observes | - | list_margin |
| item | The pack, known by the code on the pack (GTIN) | `products`: gtin<br>`pos_lines`: gtin_scanned<br>`shipping_notice_lines`: gtin | observes (till scan); copy (notice) | 7 | - |
| store order | A product asked of the warehouse | `store_orders`: order_id, sku, cases, units, created_ts | observes | - | cases_ordered, store_orders_count, fill_rate, lead_time |
| pick | A product line picked for an order | `pick_confirmations`: order_id, shipment_id, line, sku, slot, cases_ordered, cases_confirmed | observes the slot only (a scan of the slot label) | 7 | pick_accuracy, otif_delivery, otif_line |
| case | Cases of an item on a pallet, as notified | `shipping_notice_lines`: shipment_id, sscc, line, order_id, sku, cases, units | copy of the picks | 7, 12 | fill_rate, shipped_kg |
| pallet | A labelled pallet | `pallets`: sscc, shipment_id, cases, notice_kg, weight_check | copy of the notice; never weighed | 12 | pallets_per_shipment, shipped_kg |
| shipment | A truck from the warehouse | `shipments`: shipment_id, vehicle, dispatched_ts, slot_start, slot_end, arrived_ts, pallets | observes | 8 | on_time, otif_delivery, otif_line, transit_time, pallets_per_shipment |
| receiving | A pallet line received at the back door | `goods_receipts`: grn_id, shipment_id, sscc, line, asn_sku, sku_booked, units_booked, received_ts | copy of the notice (booked by label scan) | 8, 12 | receipt_accuracy, lead_time |
| stock | What is on hand: believed (books) and seen (audits, counts) | `inventory_book`: date, sku, book_on_hand_close<br>`shelf_audits`: audit_ts, sku, status<br>`stock_counts`: count_ts, sku, book_before, counted, adjustment | books = belief (copy); audits and counts observe | 1, 2 | osa, osa_by_sku, book_stock_close, days_cover, count_accuracy, count_variance_pct |
| stock change | A correction or movement of stock, with a reason | `stock_counts`: adjustment, trigger<br>`dc_stock_adjustments`: sku, slot, units, cases, value_at_cost_inr, reason<br>`write_offs`: date, sku, units, reason<br>`fresh_deliveries`: delivery_ts, sku, units, crates, use_by | observes | 5, 6 | count_adjust_units, dc_adjust, write_off_units, write_off_by_reason, write_off_rate, fresh_units, fresh_life |
| forecast | A prediction of demand per product per day | `forecasts`: date, sku, forecast_units_per_day, reorder_point, order_up_to, ordered_units | copy (28-day mean of recorded sales) | 4 | forecast_wmape, forecast_bias, ordered_units, book_vs_prev_close |
| demand | What shoppers wanted, met or not | none | NOT RECORDED | 3, 4 | - |
| sale | An item sold | `daily_sales`: date, sku, units_sold, revenue_inr<br>`pos_lines`: bill_id, line, sku_scanned, qty, unit_price, line_amount | daily_sales is a copy of till lines; till lines observe (eleven followed items only) | 3 | units_sold, revenue, realised_price |
| lost sale | Demand that found an empty shelf | none | NOT RECORDED | 3 | - |
| bill | One checkout | `pos_payments`: bill_id<br>`pos_lines`: bill_id | observes (counted from approved payments) | 10 | bills, takings, avg_bill, complaint_rate |
| payment | One try to pay a bill by one tender | `pos_payments`: bill_id, attempt, tender, till_status, amount_inr, rrn | observes the till's answer; a timeout is 'not known yet' | 9, 10 | tender_mix, second_payment_bills, retry_attempts, retry_gap_seconds, upi_attempts, upi_success_till, upi_tech_fail, upi_decline, upi_timeout |
| debit | Money taken from the customer's account, as the provider saw it | `psp_upi_report`: rrn, initiated_ts, amount_inr, status, status_ts | observes (the final word on whether the customer was debited) | 9, 10 | upi_success_provider, extra_debits |
| settlement | A day's UPI money credited to the store | `upi_settlements`: settlement_date, upi_credits, gross_inr, refunds_inr, mdr_inr, net_inr | copy (arithmetic on the provider's day) | 12 | settlement_totals, mdr_rate, settle_check |
| complaint | A customer complaint about a debit | `customer_complaints`: complaint_ts, kind, amount_inr, bill_id, rrn, resolved_ts, resolution | observes | 11 | complaints, complaint_rate, refund_wait_complaint |
| refund | Money returned for a debit | `upi_refunds`: refund_id, rrn, bill_id, amount_inr, requested_ts, completed_ts | observes | 11 | refunds, refund_cover, refund_wait_debit, refund_wait_complaint |

## Ontology links and how the records join

| Link | Between | Records | Kind |
|---|---|---|---|
| comesInPack | product -> item | products.sku = ..., products.gtin | join |
| pickedAs | order -> pick | store_orders(order_id, sku) = pick_confirmations(order_id, sku) | join |
| takesCase | pick -> case | pick_confirmations(shipment_id, line) = shipping_notice_lines(shipment_id, line) | join |
| loadedOn | case -> pallet | shipping_notice_lines.sscc = pallets.sscc | join |
| carriedBy | pallet -> shipment | pallets.shipment_id = shipments.shipment_id | join |
| endsIn | shipment -> receiving | shipments.shipment_id = goods_receipts.shipment_id | join |
| addsTo | receiving -> stock | no key: inventory_book = yesterday + receipts + fresh deliveries - sales - write-offs + counts (a ledger, 297 of 297 days agree) | ledger |
| changes | stock change -> stock | by product and day: stock_counts, write_offs, dc_stock_adjustments against inventory_book (sku, date) | by day |
| predicts | forecast -> demand | demand is not recorded | not recorded |
| soldAs | stock -> sale | by product and day: inventory_book (sku, date) with daily_sales (sku, date) | by day |
| metAs | demand -> sale | demand is not recorded | not recorded |
| unmetAs | demand -> lost sale | neither is recorded | not recorded |
| lineOn | sale -> bill | pos_lines.bill_id = pos_payments.bill_id (partial: lines hold only the followed items) | join |
| paidBy | bill -> payment | pos_payments.bill_id (one approved payment per June bill) | join |
| mayEndIn | payment -> debit | pos_payments.rrn = psp_upi_report.rrn (a timeout has no rrn) | join |
| creditedIn | debit -> settlement | by day: the day after psp_upi_report.status_ts = upi_settlements.settlement_date | by day |
| returnedBy | debit -> refund | psp_upi_report.rrn = upi_refunds.rrn | join |
| asksFor | complaint -> refund | customer_complaints.rrn = upi_refunds.rrn | join |

Of 18 links, 11 join on a key, 4 join by product and day or by the ledger, and 3 cannot be followed because demand and lost sales are not recorded.

## Rules and what they govern

| Rule | Says | Concepts | Metrics it shapes |
|---|---|---|---|
| 1 | Available means on the shelf; book stock is a belief | stock | book_stock_close, count_accuracy, count_variance_pct, days_cover, osa, osa_by_sku |
| 2 | Silence is a question | stock | book_stock_close, count_accuracy, count_variance_pct, days_cover, osa, osa_by_sku |
| 3 | Demand is not sales; lost sales are not recorded | demand, sale, lost sale | realised_price, revenue, units_sold |
| 4 | Score a forecast against demand, not sales | forecast, demand | book_vs_prev_close, forecast_bias, forecast_wmape, ordered_units |
| 5 | Every stock correction has a reason; mirror corrections are one event | stock change | count_adjust_units, dc_adjust, fresh_life, fresh_units, write_off_by_reason, write_off_rate, write_off_units |
| 6 | Fresh stock expires: count waste and the empty shelf together | stock change | count_adjust_units, dc_adjust, fresh_life, fresh_units, write_off_by_reason, write_off_rate, write_off_units |
| 7 | An item is the pack, matched on its code | item, pick, case | fill_rate, otif_delivery, otif_line, pick_accuracy, shipped_kg |
| 8 | A delivery is on time, in full and right, checked at the door | shipment, receiving | lead_time, on_time, otif_delivery, otif_line, pallets_per_shipment, receipt_accuracy, transit_time |
| 9 | A payment has three witnesses; a timeout is not known yet | payment, debit | extra_debits, retry_attempts, retry_gap_seconds, second_payment_bills, tender_mix, upi_attempts, upi_decline, upi_success_provider, upi_success_till, upi_tech_fail, upi_timeout |
| 10 | One bill, one payment; a debit with no approved payment is a charge twice | bill, payment, debit | avg_bill, bills, complaint_rate, extra_debits, retry_attempts, retry_gap_seconds, second_payment_bills, takings, tender_mix, upi_attempts, upi_decline, upi_success_provider, upi_success_till, upi_tech_fail, upi_timeout |
| 11 | A refund answers a debit; the clock starts at the debit | complaint, refund | complaint_rate, complaints, refund_cover, refund_wait_complaint, refund_wait_debit, refunds |
| 12 | Every record observes the world or copies another record | case, pallet, receiving, settlement | fill_rate, lead_time, mdr_rate, pallets_per_shipment, receipt_accuracy, settle_check, settlement_totals, shipped_kg |

## Metric to concept

| Metric | Layer | Concepts | Tables it reads |
|---|---|---|---|
| Units sold (`units_sold`) | schema | sale | daily_sales |
| Revenue (followed items) (`revenue`) | schema | sale | daily_sales |
| Average realised price per unit (`realised_price`) | schema | sale | daily_sales |
| Bills (`bills`) | ontology | bill | pos_payments |
| Takings (`takings`) | ontology | bill | pos_payments |
| Average bill value (`avg_bill`) | ontology | bill | pos_payments |
| Tender mix (`tender_mix`) | schema | payment | pos_payments |
| Bills needing a second payment attempt (`second_payment_bills`) | schema | payment | pos_payments |
| Retry payment attempts (`retry_attempts`) | schema | payment | pos_payments |
| Seconds between a failed first payment attempt and the second (`retry_gap_seconds`) | ontology | payment | pos_payments |
| Dates the forecast's book stock differs from the previous day's closing book stock (`book_vs_prev_close`) | ontology | forecast | forecasts, inventory_book |
| List margin per unit (`list_margin`) | knowledge | product | products |
| Write-off units (`write_off_units`) | schema | stock change | write_offs |
| Write-offs by reason (`write_off_by_reason`) | schema | stock change | write_offs |
| Write-off rate (`write_off_rate`) | schema | stock change | write_offs, daily_sales |
| On-shelf availability (`osa`) | ontology | stock | shelf_audits |
| On-shelf availability by product (`osa_by_sku`) | ontology | stock | shelf_audits |
| Book stock at the last day (`book_stock_close`) | schema | stock | inventory_book |
| Days of cover (`days_cover`) | schema | stock | inventory_book, daily_sales |
| Count accuracy (`count_accuracy`) | schema | stock | stock_counts |
| Count adjustments (net and gross) (`count_adjust_units`) | schema | stock change | stock_counts |
| Average count variance (`count_variance_pct`) | schema | stock | stock_counts |
| Fresh units delivered (`fresh_units`) | schema | stock change | fresh_deliveries |
| Shelf life at delivery (`fresh_life`) | schema | stock change | fresh_deliveries |
| Forecast error (WMAPE vs recorded sales) (`forecast_wmape`) | knowledge | forecast | forecasts, daily_sales |
| Forecast bias (`forecast_bias`) | knowledge | forecast | forecasts, daily_sales |
| Units auto-ordered by the forecast (`ordered_units`) | schema | forecast | forecasts |
| Cases ordered (`cases_ordered`) | schema | store order | store_orders |
| Store orders (`store_orders_count`) | schema | store order | store_orders |
| Fill rate (in full, by cases) (`fill_rate`) | ontology | store order, case | store_orders, shipping_notice_lines |
| Pick accuracy (lines in full) (`pick_accuracy`) | schema | pick | pick_confirmations |
| On-time arrival rate (`on_time`) | ontology | shipment | shipments |
| OTIF per delivery (`otif_delivery`) | ontology | pick, shipment | shipments, pick_confirmations |
| OTIF per line (`otif_line`) | ontology | pick, shipment | pick_confirmations, shipments |
| Receipt accuracy (`receipt_accuracy`) | schema | receiving | goods_receipts |
| Order-to-receipt lead time (`lead_time`) | ontology | store order, receiving | store_orders, shipping_notice_lines, goods_receipts |
| Transit time (`transit_time`) | schema | shipment | shipments |
| Pallets per shipment (`pallets_per_shipment`) | schema | pallet, shipment | shipments |
| Shipped weight (case weight) (`shipped_kg`) | ontology | case, pallet | shipping_notice_lines, products |
| Warehouse stock adjustments (`dc_adjust`) | schema | stock change | dc_stock_adjustments |
| UPI payment attempts (`upi_attempts`) | schema | payment | pos_payments |
| UPI success rate (till view) (`upi_success_till`) | ontology | payment | pos_payments |
| UPI technical failure rate (`upi_tech_fail`) | ontology | payment | pos_payments |
| UPI business decline rate (`upi_decline`) | ontology | payment | pos_payments |
| UPI timeout rate (`upi_timeout`) | ontology | payment | pos_payments |
| UPI success rate (provider's final status) (`upi_success_provider`) | ontology | debit | psp_upi_report |
| Extra debits (`extra_debits`) | ontology | debit | psp_upi_report, pos_payments |
| Complaints about payments (`complaints`) | schema | complaint | customer_complaints |
| Complaints per 10,000 bills (`complaint_rate`) | ontology | bill, complaint | customer_complaints, pos_payments |
| Refunds (`refunds`) | schema | refund | upi_refunds |
| Refund coverage of extra debits (`refund_cover`) | ontology | refund | psp_upi_report, pos_payments, upi_refunds |
| Refund wait (from the extra debit) (`refund_wait_debit`) | ontology | refund | upi_refunds, psp_upi_report |
| Refund wait (from the complaint) (`refund_wait_complaint`) | ontology | complaint, refund | upi_refunds, customer_complaints |
| UPI settlement totals (`settlement_totals`) | schema | settlement | upi_settlements |
| MDR rate (`mdr_rate`) | ontology | settlement | upi_settlements |
| Settlement identity (net = gross - refunds - MDR) (`settle_check`) | ontology | settlement | upi_settlements |

## Knowledge layer: concepts with no records

| Concept | What is recorded instead | Registry term |
|---|---|---|
| demand | recorded sales while the shelf had stock; shelf audits show empty shelves | forecast_vs_demand, absent_event |
| lost sale | nothing; any estimate must say how it was made | absent_event |
| shopper | the bill | shopper_count, basket_value, person_identity |
| true margin | list margin | list_margin |
| hours off the shelf | the 11:00 audit snapshot | shelf_hours |
| restock time | receipt at the back door | restock_times |
| cause | the coded reason or trigger on the row | cause |

## Note

Metrics whose source tables are wider than the concepts they are listed under: book_vs_prev_close: inventory_book; write_off_rate: daily_sales; days_cover: daily_sales; forecast_wmape: daily_sales; forecast_bias: daily_sales; lead_time: shipping_notice_lines; shipped_kg: products; extra_debits: pos_payments; refund_cover: pos_payments, psp_upi_report; refund_wait_debit: psp_upi_report. Joins across concepts are carried by the links above.