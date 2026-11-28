# Store 014 data model

Source: the 21 June tables of Store 014 (India grocery). Tables, columns and counts are read from the records; keys and links were found by testing the data (unique columns, and whether every value in one table exists in the other).

- **Tables:** 21 in three areas: store (11), warehouse (5), payments (5)
- **Columns:** 140
- **Relationships:** 33 checked links + 1 daily-total link

## How to read it

- Key = columns whose values never repeat together.
- `1:many` = one parent row, many child rows. `1:1` = at most one each side.
- Two columns are EMPTY in every row: `psp_upi_report.bill_ref` and `pos_payments.note`. They exist in the model but hold nothing.
- Time columns marked *date* hold a day only, no time of day.

## ER diagram

![ER diagram](store-014-er-diagram.png)

```mermaid
erDiagram
  products ||--o{ daily_sales : "sku = sku"
  products ||--o{ forecasts : "sku = sku"
  products ||--o{ fresh_deliveries : "sku = sku"
  products ||--o{ inventory_book : "sku = sku"
  products ||--o{ shelf_audits : "sku = sku"
  products ||--o{ stock_counts : "sku = sku"
  products ||--o{ store_orders : "sku = sku"
  products ||--o{ write_offs : "sku = sku"
  products ||--o{ dc_stock_adjustments : "sku = sku"
  products ||--o{ pos_lines : "sku = sku_scanned"
  products ||--o{ pos_lines : "gtin = gtin_scanned"
  products ||--o{ shipping_notice_lines : "sku = sku"
  products ||--o{ shipping_notice_lines : "gtin = gtin"
  products ||--o{ pick_confirmations : "sku = sku"
  products ||--o{ goods_receipts : "sku = asn_sku"
  products ||--o{ goods_receipts : "sku = sku_booked"
  store_orders ||--o| shipping_notice_lines : "order_id + sku = order_id + sku"
  store_orders ||--o| pick_confirmations : "order_id + sku = order_id + sku"
  shipments ||--o{ shipping_notice_lines : "shipment_id = shipment_id"
  shipments ||--o{ pallets : "shipment_id = shipment_id"
  shipments ||--o{ pick_confirmations : "shipment_id = shipment_id"
  shipments ||--o{ goods_receipts : "shipment_id = shipment_id"
  pallets ||--o{ shipping_notice_lines : "sscc = sscc"
  pallets ||--o{ goods_receipts : "sscc = sscc"
  shipping_notice_lines ||--o| goods_receipts : "shipment_id + line = shipment_id + line"
  shipping_notice_lines ||--o| pick_confirmations : "shipment_id + line = shipment_id + line"
  pos_payments ||--o{ customer_complaints : "bill_id = bill_id"
  pos_payments ||--o{ upi_refunds : "bill_id = bill_id"
  pos_payments ||--o{ pos_lines : "bill_id = bill_id"
  psp_upi_report ||--o| pos_payments : "rrn = rrn"
  psp_upi_report ||--o| customer_complaints : "rrn = rrn"
  psp_upi_report ||--o| upi_refunds : "rrn = rrn"
  upi_refunds ||--o| customer_complaints : "rrn = rrn"
```

## Relationships

| Parent | Key | Child | Key | Cardinality | Note |
|---|---|---|---|---|---|
| products | sku | daily_sales | sku | 1:many | every row |
| products | sku | forecasts | sku | 1:many | 7 of 11 products forecast |
| products | sku | fresh_deliveries | sku | 1:many | 4 fresh products |
| products | sku | inventory_book | sku | 1:many |  |
| products | sku | shelf_audits | sku | 1:many |  |
| products | sku | stock_counts | sku | 1:many |  |
| products | sku | store_orders | sku | 1:many | 7 products |
| products | sku | write_offs | sku | 1:many | 7 products |
| products | sku | dc_stock_adjustments | sku | 1:many |  |
| products | sku | pos_lines | sku_scanned | 1:many | what the till scanned |
| products | gtin | pos_lines | gtin_scanned | 1:many | barcode scanned |
| products | sku | shipping_notice_lines | sku | 1:many |  |
| products | gtin | shipping_notice_lines | gtin | 1:many |  |
| products | sku | pick_confirmations | sku | 1:many |  |
| products | sku | goods_receipts | asn_sku | 1:many | SKU on the shipping notice |
| products | sku | goods_receipts | sku_booked | 1:many | SKU actually booked at receipt |
| store_orders | order_id + sku | shipping_notice_lines | order_id + sku | 1:1 | every order line is shipped as one notice line |
| store_orders | order_id + sku | pick_confirmations | order_id + sku | 1:1 | every order line is picked once |
| shipments | shipment_id | shipping_notice_lines | shipment_id | 1:many | 25 shipments, 70 notice lines |
| shipments | shipment_id | pallets | shipment_id | 1:many | 30 pallets |
| shipments | shipment_id | pick_confirmations | shipment_id | 1:many |  |
| shipments | shipment_id | goods_receipts | shipment_id | 1:many |  |
| pallets | sscc | shipping_notice_lines | sscc | 1:many | a pallet carries several lines |
| pallets | sscc | goods_receipts | sscc | 1:many |  |
| shipping_notice_lines | shipment_id + line | goods_receipts | shipment_id + line | 1:1 | each notice line is received once |
| shipping_notice_lines | shipment_id + line | pick_confirmations | shipment_id + line | 1:1 | each notice line comes from one pick |
| pos_payments | bill_id | customer_complaints | bill_id | 1:many | all 24 complaint bills are in payments |
| pos_payments | bill_id | upi_refunds | bill_id | 1:many | all 21 refund bills are in payments |
| pos_payments | bill_id | pos_lines | bill_id | 1:many | partial: lines hold only the followed items; 13,851 of 27,760 line bills have a payment row (payments are June only) |
| psp_upi_report | rrn | pos_payments | rrn | 1:1 | every UPI payment with an rrn is in the bank report; the report has 48 more rrn values the till never recorded |
| psp_upi_report | rrn | customer_complaints | rrn | 1:1 | all 26 complaints |
| psp_upi_report | rrn | upi_refunds | rrn | 1:1 | all 23 refunds |
| upi_refunds | rrn | customer_complaints | rrn | 1:1 | 23 of 26 complaints have a refund; 3 do not |

Looser link:

- upi_settlements.settlement_date ↔ psp_upi_report (status_ts / initiated_ts): by day only: daily totals, no row link (upi_credits, gross_inr, refunds_inr, mdr_inr, net_inr)

## Joinable identifiers

Columns holding the same identifier (the join groups the planner accepts): **bill**: bill_id; **grn**: grn_id; **gtin**: gtin, gtin_scanned; **order**: order_id; **refund**: refund_id; **rrn**: rrn; **shipment**: shipment_id; **sku**: asn_sku, sku, sku_booked, sku_scanned; **sscc**: sscc

## Store tables

### daily_sales  (308 rows)

- Source file: `daily-sales-june`
- One row per: units and revenue of one product on one day
- Role: copies; date column: `date`; covers 2026-06-01 to 2026-06-28
- Keys: (date, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| date | date |  | PK | 0 | 28 | 2026-06-01 to 2026-06-28 |
| sku | text |  | PK FK→products | 0 | 11 | e.g. ATTA-WW-10KG |
| units_sold | number | units, additive |  | 0 | 119 | 0.0 to 514.0 |
| revenue_inr | number | rupees, additive |  | 0 | 205 | 0.0 to 13960.0 |

### forecasts  (196 rows)

- Source file: `forecasts-june`
- One row per: one product's forecast for one day
- Role: copies; date column: `date`; covers 2026-06-01 to 2026-06-28
- Keys: (date, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| date | date |  | PK | 0 | 28 | 2026-06-01 to 2026-06-28 |
| sku | text |  | PK FK→products | 0 | 7 | e.g. ATTA-WW-10KG |
| forecast_units_per_day | number | units, additive |  | 0 | 146 | 9.25 to 30.29 |
| sigma | number | units, not additive |  | 0 | 158 | 3.49 to 14.8 |
| reorder_point | number | units, not additive |  | 0 | 26 | 17.0 to 51.0 |
| order_up_to | number | units, not additive |  | 0 | 52 | 36.0 to 110.0 |
| book_on_hand | number | units, not additive |  | 0 | 78 | 0.0 to 238.0 |
| on_order | number | units, not additive |  | 0 | 1 | 0.0 to 0.0 |
| ordered_units | number | units, additive |  | 0 | 21 | 0.0 to 90.0 |
| method | text (coded) |  |  | 0 | 1 | 28-day mean of recorded sales |

### fresh_deliveries  (112 rows)

- Source file: `fresh-deliveries-june`
- One row per: one product on one fresh route delivery
- Role: observes; date column: `delivery_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (delivery_ts, sku); (sku, use_by)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| delivery_ts | datetime |  | PK | 0 | 28 | 2026-06-01T05:30 to 2026-06-28T05:30 |
| route | text (coded) |  |  | 0 | 2 | R-07, R-12 |
| sku | text |  | PK FK→products | 0 | 4 | e.g. BREAD-WHITE-400G |
| units | number | units, additive |  | 0 | 18 | 59.0 to 338.0 |
| crates | number | crates, additive |  | 0 | 6 | 3.0 to 15.0 |
| use_by | date |  |  | 0 | 30 | 2026-06-02 to 2026-07-01 |

### goods_receipts  (70 rows)

- Source file: `goods-receipts-june`
- One row per: one pallet line received at the back door
- Role: observes; date column: `received_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (grn_id, line); (grn_id, asn_sku); (grn_id, sku_booked)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| grn_id | text |  | PK | 0 | 25 | e.g. GRN-260601 |
| shipment_id | text |  | FK→shipping_notice_lines | 0 | 25 | e.g. SHP-260601 |
| sscc | text |  | FK→pallets | 0 | 30 | e.g. 029000010000010320 |
| line | text |  | PK FK→shipping_notice_lines | 0 | 5 | e.g. 1 |
| received_ts | datetime |  |  | 0 | 25 | 2026-06-01T06:20 to 2026-06-28T06:07 |
| asn_sku | text |  | FK→products | 0 | 7 | e.g. ATTA-WW-10KG |
| asn_units | number | units, additive |  | 0 | 21 | 22.0 to 90.0 |
| sku_booked | text |  | FK→products | 0 | 7 | e.g. ATTA-WW-10KG |
| units_booked | number | units, additive |  | 0 | 21 | 22.0 to 90.0 |
| receipt_method | text (coded) |  |  | 0 | 1 | pallet label (SSCC) scan against the shipping notice |

### inventory_book  (308 rows)

- Source file: `inventory-book-june`
- One row per: one product's closing book stock for a day
- Role: copies; date column: `date`; covers 2026-06-01 to 2026-06-28
- Keys: (date, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| date | date |  | PK | 0 | 28 | 2026-06-01 to 2026-06-28 |
| sku | text |  | PK FK→products | 0 | 11 | e.g. ATTA-WW-10KG |
| book_on_hand_close | number | packs, not additive |  | 0 | 120 | -15.0 to 294.0 |

### pos_lines  (35,485 rows)

- Source file: `pos-lines-may-june`
- One row per: one product line on a bill, for the eleven followed items only (a bill's other items are not in this table)
- Role: observes; date column: `bill_ts`; covers 2026-05-04 to 2026-06-28
- Keys: (bill_id, line)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| bill_id | text |  | PK FK→pos_payments | 0 | 27,760 | e.g. B260504-000000 |
| bill_ts | datetime |  |  | 0 | 20,900 | 2026-05-04T07:00 to 2026-06-28T21:55 |
| line | text |  | PK | 0 | 5 | e.g. 1 |
| gtin_scanned | text |  | FK→products | 0 | 11 | e.g. 2900001001014 |
| sku_scanned | text |  | FK→products | 0 | 11 | e.g. ATTA-WW-10KG |
| qty | number | units, additive |  | 0 | 6 | 1.0 to 6.0 |
| unit_price | number | rupees, not additive |  | 0 | 11 | 26.0 to 499.0 |
| line_amount | number | rupees, additive |  | 0 | 30 | 26.0 to 998.0 |

### products  (11 rows)

- Source file: `products`
- One row per: one product sold in the store
- Role: observes; date column: `None`; covers None to None
- Keys: (sku); (gtin); (name)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| sku | text |  | PK | 0 | 11 | e.g. ATTA-WW-10KG |
| gtin | text |  |  | 0 | 11 | e.g. 2900001001014 |
| name | text |  |  | 0 | 11 | e.g. Curd 500 g pouch |
| pack | text |  |  | 0 | 7 | e.g. 1 L |
| case_units | number | units, not additive |  | 0 | 5 | 2.0 to 24.0 |
| case_kg | number | kg, not additive |  | 4 | 3 | 9.5 to 20.3 |
| flow | text (coded) |  |  | 0 | 2 | DC, DSD |
| dc_slot | text |  |  | 4 | 7 | e.g. A-07-03 |
| price_inr | number | rupees, not additive |  | 0 | 11 | 26.0 to 499.0 |
| cost_inr | number | rupees, not additive |  | 0 | 11 | 24.7 to 431.0 |

### shelf_audits  (88 rows)

- Source file: `shelf-audits-june`
- One row per: one product seen or not seen at an 11:00 audit
- Role: observes; date column: `audit_ts`; covers 2026-06-02 to 2026-06-26
- Keys: (audit_ts, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| audit_ts | datetime |  | PK | 0 | 8 | 2026-06-02T11:00 to 2026-06-26T11:00 |
| sku | text |  | PK FK→products | 0 | 11 | e.g. ATTA-WW-10KG |
| status | text (coded) |  |  | 0 | 2 | on shelf, empty |

### stock_counts  (25 rows)

- Source file: `stock-counts-june`
- One row per: one product counted by hand
- Role: observes; date column: `count_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (count_ts, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| count_ts | datetime |  | PK | 0 | 3 | 2026-06-01T05:45 to 2026-06-28T22:30 |
| sku | text |  | PK FK→products | 0 | 11 | e.g. ATTA-WW-10KG |
| book_before | number | packs, not additive |  | 0 | 22 | 13.0 to 377.0 |
| counted | number | packs, not additive |  | 0 | 23 | 0.0 to 351.0 |
| adjustment | number | packs, additive |  | 0 | 13 | -63.0 to 157.0 |
| trigger | text (coded) |  |  | 0 | 2 | scheduled full count, manager request after complaints |

### store_orders  (68 rows)

- Source file: `store-orders-june`
- One row per: one product on an order to the warehouse (DC)
- Role: observes; date column: `created_ts`; covers 2026-06-01 to 2026-06-27
- Keys: (order_id, sku); (sku, created_ts)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| order_id | text |  | PK | 0 | 24 | e.g. SO-260601 |
| sku | text |  | PK FK→products | 0 | 7 | e.g. ATTA-WW-10KG |
| units | number | units, additive |  | 0 | 20 | 22.0 to 90.0 |
| cases | number | cases, additive |  | 0 | 15 | 4.0 to 21.0 |
| created_ts | datetime |  |  | 0 | 24 | 2026-06-01T22:00 to 2026-06-27T22:00 |
| reason | text (coded) |  |  | 0 | 1 | auto |

### write_offs  (34 rows)

- Source file: `write-offs-june`
- One row per: one product written off on one day
- Role: observes; date column: `date`; covers 2026-06-01 to 2026-06-28
- Keys: (date, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| date | date |  | PK | 0 | 22 | 2026-06-01 to 2026-06-28 |
| sku | text |  | PK FK→products | 0 | 7 | e.g. ATTA-WW-5KG |
| units | number | units, additive |  | 0 | 18 | 1.0 to 74.0 |
| reason | text (coded) |  |  | 0 | 2 | expired, damaged |

## Warehouse tables

### pick_confirmations  (70 rows)

- Source file: `dc-pick-confirmations-june`
- One row per: one product line confirmed by a picker
- Role: observes; date column: `pick_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (pick_ts); (order_id, line); (order_id, sku)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| pick_ts | datetime |  | PK | 0 | 70 | 2026-06-01T03:00 to 2026-06-28T03:08 |
| order_id | text |  | FK→store_orders | 0 | 25 | e.g. SO-260531 |
| shipment_id | text |  | FK→shipping_notice_lines | 0 | 25 | e.g. SHP-260601 |
| line | text |  | FK→shipping_notice_lines | 0 | 5 | e.g. 1 |
| sku | text |  | FK→store_orders | 0 | 7 | e.g. ATTA-WW-10KG |
| slot | text |  |  | 0 | 7 | e.g. A-07-03 |
| cases_ordered | number | cases, additive |  | 0 | 15 | 4.0 to 21.0 |
| cases_confirmed | number | cases, additive |  | 0 | 16 | 3.0 to 21.0 |
| confirmed_by | text (coded) |  |  | 0 | 1 | slot label scan |

### dc_stock_adjustments  (2 rows)

- Source file: `dc-stock-adjustments-june`
- One row per: one correction to warehouse (DC) stock
- Role: observes; date column: `adjusted_ts`; covers 2026-06-23 to 2026-06-25
- Keys: (adjusted_ts); (sku); (slot)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| adjusted_ts | datetime |  | PK | 0 | 2 | 2026-06-23T14:20 to 2026-06-25T10:00 |
| sku | text |  | FK→products | 0 | 2 | e.g. ATTA-WW-1KG |
| slot | text |  |  | 0 | 2 | e.g. A-07-03 |
| cases | number | cases, additive |  | 0 | 2 | -16.0 to 16.0 |
| units | number | units, additive |  | 0 | 2 | -160.0 to 64.0 |
| value_at_cost_inr | number | rupees, additive |  | 0 | 2 | -7920.0 to 14592.0 |
| reason | text (coded) |  |  | 0 | 2 | short pick: slot count variance, cycle count variance |

### pallets  (30 rows)

- Source file: `pallets-june`
- One row per: one pallet with its label
- Role: copies; date column: `None`; covers 2026-06-01 to 2026-06-30
- Keys: (sscc)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| sscc | text |  | PK | 0 | 30 | e.g. 029000010000010320 |
| shipment_id | text |  | FK→shipments | 0 | 25 | e.g. SHP-260601 |
| cases | number | cases, additive |  | 0 | 18 | 4.0 to 39.0 |
| notice_kg | number | kg, additive |  | 0 | 28 | 63.2 to 773.7 |
| weight_check | text (coded) |  |  | 0 | 1 | not weighed |

### shipments  (25 rows)

- Source file: `shipments-june`
- One row per: one truck from the warehouse (DC)
- Role: observes; date column: `dispatched_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (shipment_id); (dispatched_ts); (slot_start)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| shipment_id | text |  | PK | 0 | 25 | e.g. SHP-260601 |
| vehicle | text |  |  | 0 | 1 | e.g. TRK-07 |
| dispatched_ts | datetime |  |  | 0 | 25 | 2026-06-01T04:30 to 2026-06-28T04:30 |
| slot_start | datetime |  |  | 0 | 25 | 2026-06-01T06:00 to 2026-06-28T06:00 |
| slot_end | datetime |  |  | 0 | 25 | 2026-06-01T06:30 to 2026-06-28T06:30 |
| arrived_ts | datetime |  |  | 0 | 25 | 2026-06-01T06:20 to 2026-06-28T06:07 |
| pallets | number | pallets, additive |  | 0 | 2 | 1.0 to 2.0 |

### shipping_notice_lines  (70 rows)

- Source file: `shipping-notice-lines-june`
- One row per: one product line on a shipping notice
- Role: copies; date column: `None`; covers 2026-06-01 to 2026-06-30
- Keys: (shipment_id, line); (shipment_id, sku); (shipment_id, gtin)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| shipment_id | text |  | PK FK→shipments | 0 | 25 | e.g. SHP-260601 |
| sscc | text |  | FK→pallets | 0 | 30 | e.g. 029000010000010320 |
| line | text |  | PK | 0 | 5 | e.g. 1 |
| order_id | text |  | FK→store_orders | 0 | 25 | e.g. SO-260531 |
| sku | text |  | FK→store_orders | 0 | 7 | e.g. ATTA-WW-10KG |
| gtin | text |  | FK→products | 0 | 7 | e.g. 2900001001014 |
| cases | number | cases, additive |  | 0 | 16 | 3.0 to 21.0 |
| units | number | units, additive |  | 0 | 21 | 22.0 to 90.0 |

## Payments tables

### customer_complaints  (26 rows)

- Source file: `customer-complaints-june`
- One row per: one complaint about a debit
- Role: observes; date column: `complaint_ts`; covers 2026-06-04 to 2026-06-26
- Keys: (rrn); (complaint_ts, bill_id); (bill_id, resolved_ts)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| complaint_ts | datetime |  |  | 0 | 23 | 2026-06-04T10:00:00 to 2026-06-26T17:00:00 |
| kind | text (coded) |  |  | 0 | 2 | charged twice, debited but the till said failed |
| amount_inr | number | rupees, additive |  | 0 | 24 | 73.65 to 1608.98 |
| bill_id | text |  | FK→pos_payments | 0 | 24 | e.g. B260603-090023 |
| rrn | text |  | PK FK→upi_refunds | 0 | 26 | e.g. 615416001875 |
| resolved_ts | datetime |  |  | 0 | 24 | 2026-06-06T11:00:00 to 2026-06-29T17:00:00 |
| resolution | text (coded) |  |  | 0 | 2 | refunded after the store matched the credit by hand, customer's bank returned the money |

### pos_payments  (30,949 rows)

- Source file: `pos-payments-june`
- One row per: one try to pay a bill, by one tender
- Role: observes; date column: `ts`; covers 2026-06-01 to 2026-06-28
- Keys: (bill_id, attempt); (bill_id, ts)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| bill_id | text |  | PK | 0 | 30,077 | e.g. B260601-000000 |
| attempt | text |  | PK | 0 | 4 | e.g. 1 |
| ts | datetime |  |  | 0 | 30,572 | 2026-06-01T07:00:07 to 2026-06-28T21:56:21 |
| tender | text (coded) |  |  | 0 | 3 | UPI, cash, card |
| amount_inr | number | rupees, additive |  | 0 | 26,155 | 4.7 to 17558.14 |
| till_status | text (coded) |  |  | 0 | 4 | approved, declined, failed, failed: no response |
| rrn | text |  | FK→psp_upi_report | 11,831 | 19,118 | e.g. 615207000001 |
| note | text |  |  | 30,949 | 0 | **empty in every row** |

### psp_upi_report  (19,166 rows)

- Source file: `psp-upi-report-june`
- One row per: one UPI transaction as the payment provider saw it
- Role: observes; date column: `initiated_ts`; covers 2026-06-01 to 2026-06-28
- Keys: (rrn)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| rrn | text |  | PK | 0 | 19,166 | e.g. 615207000001 |
| initiated_ts | datetime |  |  | 0 | 19,011 | 2026-06-01T07:01:03 to 2026-06-28T21:56:21 |
| amount_inr | number | rupees, additive |  | 0 | 17,236 | 11.6 to 14543.19 |
| status | text (coded) |  |  | 0 | 3 | success, failed, returned |
| status_ts | datetime |  |  | 0 | 19,002 | 2026-06-01T07:01:03 to 2026-06-28T21:56:21 |
| bill_ref | text |  |  | 19,166 | 0 | **empty in every row** |

### upi_refunds  (23 rows)

- Source file: `upi-refunds-june`
- One row per: one refund sent back to a customer's bank
- Role: observes; date column: `requested_ts`; covers 2026-06-05 to 2026-06-26
- Keys: (refund_id); (rrn); (bill_id, requested_ts)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| refund_id | text |  | PK | 0 | 23 | e.g. RF-002766 |
| rrn | text |  | FK→psp_upi_report | 0 | 23 | e.g. 615521002766 |
| bill_id | text |  | FK→pos_payments | 0 | 21 | e.g. B260604-140026 |
| amount_inr | number | rupees, additive |  | 0 | 21 | 143.11 to 1608.98 |
| trigger | text (coded) |  |  | 0 | 1 | customer complaint |
| requested_ts | datetime |  |  | 0 | 20 | 2026-06-05T12:00:00 to 2026-06-26T17:00:00 |
| completed_ts | datetime |  |  | 0 | 21 | 2026-06-08T13:00:00 to 2026-06-29T17:00:00 |

### upi_settlements  (29 rows)

- Source file: `upi-settlements-june`
- One row per: one day's UPI money credited to the store
- Role: copies; date column: `settlement_date`; covers 2026-06-02 to 2026-06-30
- Keys: (settlement_date)

| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |
|---|---|---|---|---|---|---|
| settlement_date | date |  | PK | 0 | 29 | 2026-06-02 to 2026-06-30 |
| upi_credits | number | credits, additive |  | 0 | 29 | 0.0 to 906.0 |
| gross_inr | number | rupees, additive |  | 0 | 29 | 0.0 to 542314.25 |
| refunds_inr | number | rupees, additive |  | 0 | 12 | 0.0 to 3261.02 |
| mdr_inr | number | rupees, additive |  | 0 | 1 | 0.0 to 0.0 |
| net_inr | number | rupees, additive |  | 0 | 29 | -781.86 to 541781.54 |
