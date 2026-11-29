# Store 014 semantic layer: KPIs and calculated metrics

The business meaning of Store 014's numbers, in one place: each metric's definition, formula, the tables it reads, the SQL that computes it and the June 2026 value computed from the records. Table names are those of the data model (`store-014-data-model.md`).

- **Metrics:** 84
- **Ontology metrics (defined in the ontology):** 18; **derived (proposed here, owner to confirm):** 66
- **Layer** says what it takes to answer: *schema* = tables, columns and joins along the data model; *ontology* = a business definition on top; *knowledge* = the thing is not recorded, so only a labelled stand-in is given.
- Every value was computed from the records by `run_metrics.py`; the OTIF, technical-failure, extra-debit and refund-wait values match the headline figures already published in the series.

## Rules that govern every metric

1. **Availability is the shelf, not the books.** Book stock is a belief; shelf audits and counts observe (rules 1, 2).
2. **Demand is not sales and is not recorded.** Lost sales are not recorded; a forecast is scored against recorded sales only as a stand-in (rules 3, 4).
3. **Sales tables hold only the eleven followed items.** Takings and bills come from approved payments, which cover everything on the bill.
4. **A delivery is on time, in full and right.** The notice, pallet label and receipt are copies of each other; only a count or a weigh can contradict them (rules 7, 8, 12).
5. **A payment has three witnesses:** the till, UPI and the banks. A timeout means not known yet; UPI's final status decides (rule 9).
6. **One bill, one payment.** A provider success with no approved till payment is an extra debit, a customer charged twice until proven otherwise (rule 10).
7. **A refund answers a debit, and the wait starts at the debit,** not at the complaint (rule 11). Always say which clock.
8. **A bill stands in for a shopper.** There is no customer identity.

## Catalogue at a glance

| Area | Metric | Layer | June value |
|---|---|---|---|
| Sales | Units sold | schema | 19,265 units |
| Sales | Revenue (followed items) | schema | 1,243,937 rupees |
| Sales | Average realised price per unit | schema | 64.57 rupees per unit |
| Sales | Bills | ontology | 30,077 bills |
| Sales | Takings | ontology | 17,570,666.87 rupees |
| Sales | Average bill value | ontology | 584.19 rupees |
| Sales | Tender mix | schema | see below  |
| Sales | Bills needing a second payment attempt | schema | 846 bills |
| Sales | Retry payment attempts | schema | 872 attempts |
| Sales | Seconds between a failed first payment attempt and the second | ontology | see below  |
| Stock | Dates the forecast's book stock differs from the previous day's closing book stock | ontology | see below  |
| Sales | List margin per unit | knowledge | see below  |
| Stock | Write-off units | schema | 504 units |
| Stock | Write-offs by reason | schema | see below  |
| Stock | Write-off rate | schema | 3.2 % |
| Stock | On-shelf availability | ontology | 96.6 % |
| Stock | On-shelf availability by product | ontology | see below  |
| Stock | Book stock at the last day | schema | see below  |
| Stock | Days of cover | schema | see below  |
| Stock | Count accuracy | schema | 16 % |
| Stock | Count adjustments (net and gross) | schema | 38 / 406  |
| Stock | Average count variance | schema | 23.7 % |
| Stock | Fresh units delivered | schema | 15852 / 784  |
| Stock | Shelf life at delivery | schema | 2 days |
| Forecast | Forecast error (WMAPE vs recorded sales) | knowledge | 28.9 % |
| Forecast | Forecast bias | knowledge | 0.9 % |
| Forecast | Units auto-ordered by the forecast | schema | 4,130 units |
| Supply | Cases ordered | schema | 689 cases |
| Supply | Store orders | schema | 24 orders |
| Supply | Fill rate (in full, by cases) | ontology | 99.56 % |
| Supply | Pick accuracy (lines in full) | schema | 97.1 / 70  |
| Supply | On-time arrival rate | ontology | 23 / 25 / 92  |
| Supply | OTIF per delivery | ontology | 22 / 25 / 88  |
| Supply | OTIF per line | ontology | 63 / 70 / 90  |
| Supply | Receipt accuracy | schema | 100 / 70  |
| Supply | Order-to-receipt lead time | ontology | 8.4 hours |
| Supply | Transit time | schema | 1.85 hours |
| Supply | Pallets per shipment | schema | 1.2 / 30  |
| Supply | Shipped weight (case weight) | ontology | 11,766 kg |
| Supply | Warehouse stock adjustments | schema | -96 / 6672  |
| Payments | UPI payment attempts | schema | 19,166 attempts |
| Payments | UPI success rate (till view) | ontology | 95.92 % |
| Payments | UPI technical failure rate | ontology | 193 / 145 / 19166 / 1.01 / 0.76  |
| Payments | UPI business decline rate | ontology | 589 / 3.07  |
| Payments | UPI timeout rate | ontology | 48 / 0.25  |
| Payments | UPI success rate (provider's final status) | ontology | see below  |
| Payments | Extra debits | ontology | 26 / 13366.06  |
| Payments | Complaints about payments | schema | see below  |
| Payments | Complaints per 10,000 bills | ontology | 8.6 per 10,000 bills |
| Payments | Refunds | schema | 23 / 11301.86 / 23  |
| Payments | Refund coverage of extra debits | ontology | 23 / 26 / 88.5  |
| Payments | Refund wait (from the extra debit) | ontology | median 4.86, max 7.8 (n = 23)  |
| Payments | Refund wait (from the complaint) | ontology | median 3.0, max 5.0 (n = 23)  |
| Payments | UPI settlement totals | schema | 10798593.78 / 11301.86 / 0 / 10787291.92 / 18410  |
| Payments | MDR rate | ontology | 0 % |
| Payments | Settlement identity (net = gross - refunds - MDR) | ontology | 29 / 29  |
| Payments | Final approved tender after a UPI failure | ontology | see below  |
| Payments | Bills paid with two different methods | schema | 0 / 476 / 30077  |
| Supply | Implied pallet tare weight | ontology | see below  |
| Payments | Times a bill was charged (extra debits counted) | ontology | see below  |
| Payments | Provider's final status of the UPI timeouts | ontology | see below  |
| Sales | Bill approved amount vs sum of till lines | ontology | 13851 / 0 / 13851  |
| Payments | Refund time from request to completion | schema | median 72.0, max 120.0 (n = 23)  |
| Payments | Complaint resolution time | schema | median 72.0, max 120.0 (n = 26)  |
| Payments | Provider confirmation delay (success rows) | schema | median 0.0, max 97206.0 (n = 18410)  |
| Sales | Atta sold: units and kilograms | schema | 1680 / 6531  |
| Payments | UPI bills above 2,000 rupees and a 0.4% fee capped at 300 | ontology | 653 / 1976389.91 / 7905.56 / 0  |
| Payments | UPI technical decline rate | ontology | 145 / 48 / 19166 / 0.76 / 1.01  |
| Payments | Bills retried by UPI after a decline | ontology | 301 / 306  |
| Payments | Refunds slower than 5 days, counted from the customer's debit | ontology | 23 / 10 / 7.8 / 3  |
| Sales | Share of daily takings by tender | schema | see below  |
| Payments | UPI share of approved payments by day | schema | see below  |
| Sales | Largest single-day drop in units sold | schema | see below  |
| Stock | Longest run of days with no write-off | schema | 2 / 2026-06-06 / 2026-06-07  |
| Stock | Share of delivered fresh units written off | schema | see below  |
| Stock | Products never written off and never seen empty | schema | see below  |
| Stock | Inventory value at cost on the last day | schema | see below  |
| Sales | Bags of 5 kg atta per day, two ways | schema | 1198 / 50 / 56 / 23.96 / 21.39  |
| Sales | Sugar units sold by week | schema | see below  |
| Stock | Stock corrections at cost: warehouse and store | schema | see below  |
| Stock | Units lost: written off, and count corrections | schema | see below  |
| Payments | UPI timeouts matched to provider rows within 60 seconds on amount | ontology | see below  |
| Payments | UPI payments started and not finished: till and provider views | ontology | 145 / 48 / 26 / 750 / 6  |
| Payments | Bills with three or more payment attempts, with the sequence | schema | see below  |

## Sales

### Units sold

- **Definition:** Packs sold of the eleven followed items.
- **Formula:** `sum(daily_sales.units_sold)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales  
- **Unit:** units
- **Caveat:** Only the eleven followed items, not the whole store.

```sql
select sum(units_sold) from daily_sales
```

**June value:**

19,265

### Revenue (followed items)

- **Definition:** Rupees sold of the eleven followed items.
- **Formula:** `sum(daily_sales.revenue_inr)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales  
- **Unit:** rupees
- **Caveat:** Not the store's takings: takings come from approved payments.

```sql
select round(sum(revenue_inr),2) from daily_sales
```

**June value:**

1,243,937

### Average realised price per unit

- **Definition:** Revenue per unit sold.
- **Formula:** `revenue / units_sold`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales  
- **Unit:** rupees per unit
- **Caveat:** Mixes pack sizes; use per product for meaning.

```sql
select round(sum(revenue_inr)*1.0/sum(units_sold),2) from daily_sales
```

**June value:**

64.57

### Bills

- **Definition:** Count of June bills. Every June bill has exactly one approved payment, so bills are counted from approved payments.
- **Formula:** `count(distinct bill_id) where till_status = 'approved'`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments  
- **Unit:** bills
- **Caveat:** Till lines hold only the eleven items, so they cannot count bills. No payments exist before June. A bill stands in for a shopper.

```sql
select count(distinct bill_id) from pos_payments where till_status='approved'
```

**June value:**

30,077

### Takings

- **Definition:** Total sales of the store: the sum of approved payments.
- **Formula:** `sum(amount_inr) where till_status = 'approved'`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments  
- **Unit:** rupees
- **Caveat:** Covers all items on the bills, unlike revenue (followed items only).

```sql
select round(sum(amount_inr),2) from pos_payments where till_status='approved'
```

**June value:**

17,570,666.87

### Average bill value

- **Definition:** What one checkout cost on average.
- **Formula:** `takings / bills`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** rupees
- **Caveat:** Stand-in for what a shopper spent (basket_value): a bill is not a shopper.

```sql
select round(sum(amount_inr)*1.0/count(distinct bill_id),2) from pos_payments where till_status='approved'
```

**June value:**

584.19

### Tender mix

- **Definition:** Share of takings by way of paying.
- **Formula:** `sum(amount of approved payments by tender) / takings`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** % of takings


```sql
select tender, round(sum(amount_inr)*100.0/(select sum(amount_inr) from pos_payments where till_status='approved'),1) as pct from pos_payments where till_status='approved' group by tender order by pct desc
```

**June value:**

| tender | pct |
|---|---|
| UPI | 61.4 |
| cash | 25.8 |
| card | 12.8 |

### Bills needing a second payment attempt

- **Definition:** Bills with more than one payment attempt.
- **Formula:** `count(bills with more than one attempt)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** bills
- **Caveat:** Retries after a failure or decline.

```sql
select count(*) from (select bill_id from pos_payments group by bill_id having count(*)>1)
```

**June value:**

846

### Retry payment attempts

- **Definition:** Payment attempts beyond the first on a bill (each bill ends with one approved payment).
- **Formula:** `count(attempts) - count(distinct bills)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** attempts
- **Caveat:** The first attempt may fail, be declined or time out; a retry then pays.

```sql
select count(*) - count(distinct bill_id) from pos_payments
```

**June value:**

872

### Seconds between a failed first payment attempt and the second

- **Definition:** Average seconds from attempt 1 to attempt 2 on the same bill, split by how attempt 1 ended: 'failed: no response' or 'declined'.
- **Formula:** `avg(attempt 2 ts - attempt 1 ts), per bill, by attempt 1 till_status`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** seconds
- **Caveat:** Bills with a second attempt only. Counts bills, not shoppers.

```sql
select a1.till_status, count(*) bills, round(avg((julianday(a2.ts)-julianday(a1.ts))*86400.0),2) avg_seconds
from pos_payments a1 join pos_payments a2 on a2.bill_id=a1.bill_id and a2.attempt=2
where a1.attempt=1 and a1.till_status in ('failed: no response','declined') group by a1.till_status order by a1.till_status
```

**June value:**

| till_status | bills | avg_seconds |
|---|---|---|
| declined | 663 | 16.36 |
| failed: no response | 42 | 30 |

### List margin per unit

- **Definition:** Selling price minus the single cost per product. A list margin, not a real margin.
- **Formula:** `products.price_inr - products.cost_inr`
- **Layer:** Knowledge (stand-in; the thing itself is not recorded)
- **Source of definition:** defined in the ontology
- **Reads:** products  
- **Unit:** rupees per unit
- **Caveat:** Registry term list_margin: proxy. No discounts, wastage or freight in the cost.

```sql
select sku, price_inr, cost_inr, round(price_inr-cost_inr,2) as margin, round((price_inr-cost_inr)*100.0/price_inr,1) as margin_pct from products order by sku
```

**June value:**

| sku | price_inr | cost_inr | margin | margin_pct |
|---|---|---|---|---|
| ATTA-WW-10KG | 499 | 431 | 68 | 13.6 |
| ATTA-WW-1KG | 58 | 49.5 | 8.5 | 14.7 |
| ATTA-WW-5KG | 265 | 228 | 37 | 14 |
| BREAD-WHITE-400G | 45 | 39 | 6 | 13.3 |
| CURD-500G | 32 | 29.5 | 2.5 | 7.8 |
| DAL-TOOR-1KG | 168 | 146 | 22 | 13.1 |
| MILK-FC-500ML | 34 | 32.3 | 1.7 | 5 |
| MILK-TONED-500ML | 26 | 24.7 | 1.3 | 5 |
| OIL-SUN-1L | 152 | 134 | 18 | 11.8 |
| RICE-SM-5KG | 349 | 301 | 48 | 13.8 |
| SUGAR-1KG | 48 | 42 | 6 | 12.5 |

### Bill approved amount vs sum of till lines

- **Definition:** For bills that have till lines: how many have an approved amount equal to the sum of their line amounts.
- **Formula:** `count(bills where approved amount = sum(line_amount))`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_lines, pos_payments  
- **Unit:** bills
- **Caveat:** Till lines hold only the eleven followed items, so the line sum is below the bill amount whenever the basket had other items.

```sql
select count(*) bills_with_lines, sum(abs(a.amt - l.s) < 0.01) equal, sum(abs(a.amt - l.s) >= 0.01) differ from (select bill_id, sum(line_amount) s from pos_lines where bill_ts >= '2026-06-01' group by bill_id) l join (select bill_id, sum(amount_inr) amt from pos_payments where till_status='approved' group by bill_id) a on a.bill_id=l.bill_id
```

**June value:**

| bills_with_lines | equal | differ |
|---|---|---|
| 13,851 | 0 | 13,851 |

### Atta sold: units and kilograms

- **Definition:** Packs of atta sold in June and the weight they add up to (packs times pack size).
- **Formula:** `sum(units_sold); sum(units_sold * kg in pack)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales, products  
- **Unit:** units and kg
- **Caveat:** 1 to 28 June only.

```sql
select sum(d.units_sold) units, sum(d.units_sold*cast(substr(p.pack,1,instr(p.pack,' ')-1) as real)) kg from daily_sales d join products p on p.sku=d.sku where d.sku like 'ATTA%'
```

**June value:**

| units | kg |
|---|---|
| 1,680 | 6,531 |

### Share of daily takings by tender

- **Definition:** For each day, the share of approved takings paid by each tender.
- **Formula:** `sum(amount by tender) / sum(amount) per day`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** percent
- **Caveat:** Takings from approved payments (all items), not only the eleven followed items.

```sql
select substr(ts,1,10) day, tender, round(sum(amount_inr),2) rupees, round(100.0*sum(amount_inr)/sum(sum(amount_inr)) over (partition by substr(ts,1,10)),1) share_pct from pos_payments where till_status='approved' group by 1,2 order by 1,2
```

**June value:**

| day | tender | rupees | share_pct |
|---|---|---|---|
| 2026-06-01 | UPI | 450,061 | 59.2 |
| 2026-06-01 | card | 100,846.73 | 13.3 |
| 2026-06-01 | cash | 208,842.24 | 27.5 |
| 2026-06-02 | UPI | 401,860.81 | 63.3 |
| 2026-06-02 | card | 62,253.18 | 9.8 |
| 2026-06-02 | cash | 170,621.8 | 26.9 |
| 2026-06-03 | UPI | 382,500.8 | 62.5 |
| 2026-06-03 | card | 76,673.01 | 12.5 |
| 2026-06-03 | cash | 152,490.89 | 24.9 |
| 2026-06-04 | UPI | 346,755.83 | 60.6 |
| 2026-06-04 | card | 86,139.9 | 15 |
| 2026-06-04 | cash | 139,744.09 | 24.4 |
| 2026-06-05 | UPI | 366,205.72 | 64.5 |
| 2026-06-05 | card | 56,380.39 | 9.9 |
| 2026-06-05 | cash | 145,590.69 | 25.6 |
| 2026-06-06 | UPI | 489,252.16 | 62 |
| 2026-06-06 | card | 98,359.04 | 12.5 |
| 2026-06-06 | cash | 201,338.41 | 25.5 |
| 2026-06-07 | UPI | 357,236.46 | 66.1 |
| 2026-06-07 | card | 67,052.73 | 12.4 |
| 2026-06-07 | cash | 116,410.17 | 21.5 |
| 2026-06-08 | UPI | 285,952.25 | 58.8 |
| 2026-06-08 | card | 71,286.44 | 14.7 |
| 2026-06-08 | cash | 129,302.61 | 26.6 |
| 2026-06-09 | UPI | 287,941.68 | 66.6 |
| 2026-06-09 | card | 45,060.12 | 10.4 |
| 2026-06-09 | cash | 99,489.53 | 23 |
| 2026-06-10 | UPI | 422,706.24 | 62.9 |
| 2026-06-10 | card | 75,315.8 | 11.2 |
| 2026-06-10 | cash | 174,171.9 | 25.9 |
| 2026-06-11 | UPI | 354,902.71 | 64 |
| 2026-06-11 | card | 84,907.62 | 15.3 |
| 2026-06-11 | cash | 114,969.32 | 20.7 |
| 2026-06-12 | UPI | 295,393.53 | 59.6 |
| 2026-06-12 | card | 52,086.97 | 10.5 |
| 2026-06-12 | cash | 148,185.12 | 29.9 |
| 2026-06-13 | UPI | 338,839.67 | 57 |
| 2026-06-13 | card | 95,891.99 | 16.1 |
| 2026-06-13 | cash | 160,161.06 | 26.9 |
| 2026-06-14 | UPI | 541,951.31 | 61.7 |
| 2026-06-14 | card | 100,854.45 | 11.5 |
| 2026-06-14 | cash | 235,976.62 | 26.9 |
| 2026-06-15 | UPI | 311,649.47 | 57.4 |
| 2026-06-15 | card | 77,968.42 | 14.3 |
| 2026-06-15 | cash | 153,771.1 | 28.3 |
| 2026-06-16 | UPI | 391,272.22 | 59.1 |
| 2026-06-16 | card | 86,051.52 | 13 |
| 2026-06-16 | cash | 184,255.12 | 27.9 |
| 2026-06-17 | UPI | 306,055.1 | 61.2 |
| 2026-06-17 | card | 79,115.08 | 15.8 |
| 2026-06-17 | cash | 115,099.56 | 23 |
| 2026-06-18 | UPI | 418,993.69 | 62.7 |
| 2026-06-18 | card | 84,077.9 | 12.6 |
| 2026-06-18 | cash | 165,369.64 | 24.7 |
| 2026-06-19 | UPI | 510,195.41 | 62.6 |
| 2026-06-19 | card | 103,653.92 | 12.7 |
| 2026-06-19 | cash | 200,863.89 | 24.7 |
| 2026-06-20 | UPI | 362,451.59 | 62.2 |
| 2026-06-20 | card | 70,382.42 | 12.1 |
| 2026-06-20 | cash | 150,222.31 | 25.8 |
| 2026-06-21 | UPI | 420,035.86 | 58.3 |
| 2026-06-21 | card | 113,519.69 | 15.8 |
| 2026-06-21 | cash | 186,784.33 | 25.9 |
| 2026-06-22 | UPI | 392,985.24 | 61.5 |
| 2026-06-22 | card | 99,085.74 | 15.5 |
| 2026-06-22 | cash | 146,666.66 | 23 |
| 2026-06-23 | UPI | 355,555.2 | 62 |
| 2026-06-23 | card | 70,894.04 | 12.4 |
| 2026-06-23 | cash | 147,038.59 | 25.6 |
| 2026-06-24 | UPI | 350,221.49 | 54.8 |
| 2026-06-24 | card | 98,096.79 | 15.3 |
| 2026-06-24 | cash | 190,859.45 | 29.9 |
| 2026-06-25 | UPI | 341,898.1 | 64.8 |
| 2026-06-25 | card | 62,486.19 | 11.9 |
| 2026-06-25 | cash | 122,915.02 | 23.3 |
| 2026-06-26 | UPI | 491,008.1 | 63.9 |
| 2026-06-26 | card | 77,705.08 | 10.1 |
| 2026-06-26 | cash | 199,745.91 | 26 |
| 2026-06-27 | UPI | 357,260.38 | 59.5 |
| 2026-06-27 | card | 79,849.45 | 13.3 |
| 2026-06-27 | cash | 163,281.81 | 27.2 |
| 2026-06-28 | UPI | 454,085.7 | 61.4 |
| 2026-06-28 | card | 77,828.78 | 10.5 |
| 2026-06-28 | cash | 207,447.92 | 28.1 |

### Largest single-day drop in units sold

- **Definition:** Per product, the biggest percentage fall in units sold between two consecutive days; the largest fall overall is listed first, ties together.
- **Formula:** `(units - previous day's units) / previous day's units`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales  
- **Unit:** percent
- **Caveat:** Days after a zero-sale day are skipped (no percentage).

```sql
select d.sku, d.date, p.units_sold prev_units, d.units_sold units, round(100.0*(d.units_sold-p.units_sold)/p.units_sold,1) pct_change from daily_sales d join daily_sales p on p.sku=d.sku and p.date=date(d.date,'-1 day') where p.units_sold>0 and 100.0*(d.units_sold-p.units_sold)/p.units_sold = (select min(100.0*(d2.units_sold-p2.units_sold)/p2.units_sold) from daily_sales d2 join daily_sales p2 on p2.sku=d2.sku and p2.date=date(d2.date,'-1 day') where p2.units_sold>0) order by d.date, d.sku
```

**June value:**

| sku | date | prev_units | units | pct_change |
|---|---|---|---|---|
| ATTA-WW-5KG | 2026-06-12 | 1 | 0 | -100 |
| ATTA-WW-5KG | 2026-06-24 | 5 | 0 | -100 |

### Bags of 5 kg atta per day, two ways

- **Definition:** Bags sold on the till lines from 4 May to 28 June, divided by selling days and by all calendar days.
- **Formula:** `sum(qty) / days with a sale; sum(qty) / days from 4 May to 28 June`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_lines  
- **Unit:** bags
- **Caveat:** Zero-sale days (stock-outs) are counted only in the calendar-day figure.

```sql
select sum(qty) bags, count(distinct substr(bill_ts,1,10)) selling_days, 56 calendar_days, round(1.0*sum(qty)/count(distinct substr(bill_ts,1,10)),2) per_selling_day, round(1.0*sum(qty)/56,2) per_calendar_day from pos_lines where sku_scanned='ATTA-WW-5KG'
```

**June value:**

| bags | selling_days | calendar_days | per_selling_day | per_calendar_day |
|---|---|---|---|---|
| 1,198 | 50 | 56 | 23.96 | 21.39 |

### Sugar units sold by week

- **Definition:** Units of sugar sold in each week of June (1 to 28), seven days each.
- **Formula:** `sum(units_sold) by 7-day week`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales  
- **Unit:** units


```sql
select (cast(substr(date,9,2) as int)-1)/7+1 week, min(date) from_day, max(date) to_day, sum(units_sold) units from daily_sales where sku like 'SUGAR%' group by 1 order by 1
```

**June value:**

| week | from_day | to_day | units |
|---|---|---|---|
| 1 | 2026-06-01 | 2026-06-07 | 164 |
| 2 | 2026-06-08 | 2026-06-14 | 117 |
| 3 | 2026-06-15 | 2026-06-21 | 102 |
| 4 | 2026-06-22 | 2026-06-28 | 126 |


## Stock

### Dates the forecast's book stock differs from the previous day's closing book stock

- **Definition:** For each June date after the first: how many product rows have forecasts.book_on_hand different from inventory_book.book_on_hand_close of the day before. Both are in units.
- **Formula:** `forecasts.book_on_hand <> inventory_book.book_on_hand_close at date - 1 day, per date`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** forecasts, inventory_book  
- **Unit:** dates
- **Caveat:** 1 June has no previous day in the records.

```sql
select f.date, count(*) product_rows, sum(f.book_on_hand<>i.book_on_hand_close) differ
from forecasts f join inventory_book i on i.sku=f.sku and i.date=date(f.date,'-1 day')
group by f.date having differ>0 order by f.date
```

**June value:**

| date | product_rows | differ |
|---|---|---|
| 2026-06-02 | 7 | 7 |
| 2026-06-03 | 7 | 7 |
| 2026-06-04 | 7 | 7 |
| 2026-06-05 | 7 | 7 |
| 2026-06-06 | 7 | 7 |
| 2026-06-07 | 7 | 7 |
| 2026-06-08 | 7 | 7 |
| 2026-06-09 | 7 | 7 |
| 2026-06-10 | 7 | 7 |
| 2026-06-11 | 7 | 7 |
| 2026-06-12 | 7 | 6 |
| 2026-06-13 | 7 | 7 |
| 2026-06-14 | 7 | 7 |
| 2026-06-15 | 7 | 7 |
| 2026-06-16 | 7 | 7 |
| 2026-06-17 | 7 | 7 |
| 2026-06-18 | 7 | 7 |
| 2026-06-19 | 7 | 7 |
| 2026-06-20 | 7 | 7 |
| 2026-06-21 | 7 | 7 |
| 2026-06-22 | 7 | 7 |
| 2026-06-23 | 7 | 7 |
| 2026-06-24 | 7 | 6 |
| 2026-06-25 | 7 | 6 |
| 2026-06-26 | 7 | 7 |
| 2026-06-27 | 7 | 7 |
| 2026-06-28 | 7 | 7 |

### Write-off units

- **Definition:** Units removed from stock as expired or damaged.
- **Formula:** `sum(write_offs.units)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** write_offs  
- **Unit:** units


```sql
select sum(units) from write_offs
```

**June value:**

504

### Write-offs by reason

- **Definition:** Units written off, split by reason.
- **Formula:** `sum(units) group by reason`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** write_offs  
- **Unit:** units


```sql
select reason, sum(units) from write_offs group by reason
```

**June value:**

| reason | sum(units) |
|---|---|
| damaged | 15 |
| expired | 489 |

### Write-off rate

- **Definition:** Units written off per unit sold, for the same products and days.
- **Formula:** `write-off units / units sold (same SKU, 1 to 28 June)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** write_offs, daily_sales  
- **Unit:** %
- **Caveat:** Waste and the empty shelf are one decision (rule 6): read it next to availability.

```sql
select round(100.0*(select sum(units) from write_offs)/(select sum(units_sold) from daily_sales where sku in (select sku from write_offs) and date<='2026-06-28'),2)
```

**June value:**

3.2

### On-shelf availability

- **Definition:** Share of shelf audits with status 'on shelf'.
- **Formula:** `count(audits 'on shelf') / count(audits)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** shelf_audits  
- **Unit:** %
- **Caveat:** Audits are 11:00 snapshots on Tuesdays and Fridays (shelf_hours is a proxy). Book stock is a belief, not the shelf.

```sql
select round(100.0*avg(status='on shelf'),1) from shelf_audits
```

**June value:**

96.6

### On-shelf availability by product

- **Definition:** Same, per product.
- **Formula:** `as above, group by sku`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** shelf_audits  
- **Unit:** %


```sql
select sku, count(*) audits, sum(status='on shelf') on_shelf, round(100.0*avg(status='on shelf'),1) pct from shelf_audits group by sku order by pct, sku
```

**June value:**

| sku | audits | on_shelf | pct |
|---|---|---|---|
| ATTA-WW-5KG | 8 | 6 | 75 |
| SUGAR-1KG | 8 | 7 | 87.5 |
| ATTA-WW-10KG | 8 | 8 | 100 |
| ATTA-WW-1KG | 8 | 8 | 100 |
| BREAD-WHITE-400G | 8 | 8 | 100 |
| CURD-500G | 8 | 8 | 100 |
| DAL-TOOR-1KG | 8 | 8 | 100 |
| MILK-FC-500ML | 8 | 8 | 100 |
| MILK-TONED-500ML | 8 | 8 | 100 |
| OIL-SUN-1L | 8 | 8 | 100 |
| RICE-SM-5KG | 8 | 8 | 100 |

### Book stock at the last day

- **Definition:** What the books believed was on hand at the close of the last day, per product.
- **Formula:** `inventory_book.book_on_hand_close at max(date)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** inventory_book  
- **Unit:** packs
- **Caveat:** A belief (rule 1): last count + receipts - sales - write-offs. Not additive across products (pack sizes differ).

```sql
select sku, book_on_hand_close from inventory_book where date=(select max(date) from inventory_book) order by sku
```

**June value:**

| sku | book_on_hand_close |
|---|---|
| ATTA-WW-10KG | 27 |
| ATTA-WW-1KG | 168 |
| ATTA-WW-5KG | 63 |
| BREAD-WHITE-400G | 34 |
| CURD-500G | 94 |
| DAL-TOOR-1KG | 13 |
| MILK-FC-500ML | 30 |
| MILK-TONED-500ML | 95 |
| OIL-SUN-1L | 20 |
| RICE-SM-5KG | 49 |
| SUGAR-1KG | 24 |

### Days of cover

- **Definition:** Book stock at the last day divided by the average daily units sold in June.
- **Formula:** `book_on_hand_close / avg daily units_sold`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** inventory_book, daily_sales  
- **Unit:** days
- **Caveat:** Based on the books, so it inherits their error (see count accuracy).

```sql
select b.sku, b.book_on_hand_close, round(s.avg_units,1) avg_daily_units, round(b.book_on_hand_close/s.avg_units,1) days from inventory_book b join (select sku, avg(units_sold) avg_units from daily_sales group by sku) s on s.sku=b.sku where b.date=(select max(date) from inventory_book) order by days
```

**June value:**

| sku | book_on_hand_close | avg_daily_units | days |
|---|---|---|---|
| MILK-TONED-500ML | 95 | 308.9 | 0.3 |
| MILK-FC-500ML | 30 | 104.1 | 0.3 |
| BREAD-WHITE-400G | 34 | 59.8 | 0.6 |
| DAL-TOOR-1KG | 13 | 19.3 | 0.7 |
| OIL-SUN-1L | 20 | 26.7 | 0.7 |
| SUGAR-1KG | 24 | 18.2 | 1.3 |
| CURD-500G | 94 | 69.4 | 1.4 |
| RICE-SM-5KG | 49 | 21.8 | 2.3 |
| ATTA-WW-10KG | 27 | 10.3 | 2.6 |
| ATTA-WW-5KG | 63 | 20.3 | 3.1 |
| ATTA-WW-1KG | 168 | 29.5 | 5.7 |

### Count accuracy

- **Definition:** Share of hand counts where the count agreed with the books (adjustment of zero).
- **Formula:** `count(adjustment = 0) / count(counts)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** stock_counts  
- **Unit:** %
- **Caveat:** Counts look at the shelf and backroom (an observation); the books are a copy.

```sql
select round(100.0*avg(adjustment=0),1) from stock_counts
```

**June value:**

16

### Count adjustments (net and gross)

- **Definition:** Net units added or removed by counts, and the total ignoring the sign.
- **Formula:** `sum(adjustment); sum(abs(adjustment))`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** stock_counts  
- **Unit:** packs
- **Caveat:** Packs of different sizes are added together: read per product when it matters.

```sql
select sum(adjustment) net, sum(abs(adjustment)) gross from stock_counts
```

**June value:**

| net | gross |
|---|---|
| 38 | 406 |

### Average count variance

- **Definition:** Average size of the correction as a share of the books before the count.
- **Formula:** `avg(abs(adjustment) / book_before) where book_before > 0`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** stock_counts  
- **Unit:** %


```sql
select round(100.0*avg(abs(adjustment)*1.0/book_before),1) from stock_counts where book_before>0
```

**June value:**

23.7

### Fresh units delivered

- **Definition:** Units and crates delivered on the fresh routes.
- **Formula:** `sum(units); sum(crates)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** fresh_deliveries  
- **Unit:** units, crates


```sql
select sum(units) units, sum(crates) crates from fresh_deliveries
```

**June value:**

| units | crates |
|---|---|
| 15,852 | 784 |

### Shelf life at delivery

- **Definition:** Days between delivery and use-by date.
- **Formula:** `avg(use_by - delivery date)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** fresh_deliveries  
- **Unit:** days


```sql
select round(avg(julianday(use_by)-julianday(substr(delivery_ts,1,10))),2) from fresh_deliveries
```

**June value:**

2

### Longest run of days with no write-off

- **Definition:** The longest run of consecutive days, among the days the records cover (1 to 28 June), with no write-off row.
- **Formula:** `longest run of days not in write_offs.date`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** daily_sales, write_offs  
- **Unit:** days
- **Caveat:** The records end on 28 June; later days are not recorded, so they are not counted.

```sql
with days as (select distinct date d from daily_sales), z as (select d, row_number() over (order by d) rn from days where d not in (select date from write_offs)) select count(*) longest_run_days, min(d) from_day, max(d) to_day from z group by julianday(d)-rn order by 1 desc limit 1
```

**June value:**

| longest_run_days | from_day | to_day |
|---|---|---|
| 2 | 2026-06-06 | 2026-06-07 |

### Share of delivered fresh units written off

- **Definition:** For each fresh SKU: units delivered in June, units written off, and the share.
- **Formula:** `sum(write-off units) / sum(delivered units) per fresh SKU`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** fresh_deliveries, write_offs  
- **Unit:** percent
- **Caveat:** Write-offs of a SKU are not tied to a delivery, so this is a share of the month's units.

```sql
select f.sku, f.delivered, coalesce(w.written_off,0) written_off, round(100.0*coalesce(w.written_off,0)/f.delivered,2) pct from (select sku, sum(units) delivered from fresh_deliveries group by sku) f left join (select sku, sum(units) written_off from write_offs group by sku) w on w.sku=f.sku order by f.sku
```

**June value:**

| sku | delivered | written_off | pct |
|---|---|---|---|
| BREAD-WHITE-400G | 1,708 | 0 | 0 |
| CURD-500G | 1,996 | 3 | 0.15 |
| MILK-FC-500ML | 3,144 | 198 | 6.3 |
| MILK-TONED-500ML | 9,004 | 296 | 3.29 |

### Products never written off and never seen empty

- **Definition:** Products with no write-off row and no shelf-audit row marked empty.
- **Formula:** `products not in write_offs and not in shelf_audits where status = 'empty'`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** products, write_offs, shelf_audits  
- **Unit:** products


```sql
select sku, name from products where sku not in (select sku from write_offs) and sku not in (select sku from shelf_audits where status='empty') order by sku
```

**June value:**

| sku | name |
|---|---|
| ATTA-WW-10KG | Whole wheat atta 10 kg |
| ATTA-WW-1KG | Whole wheat atta 1 kg |
| BREAD-WHITE-400G | White bread 400 g |
| OIL-SUN-1L | Sunflower oil 1 L pouch |

### Inventory value at cost on the last day

- **Definition:** Book stock at the close of 28 June times each product's single cost, per product and in total.
- **Formula:** `sum(book_on_hand_close * cost_inr) at the last date`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** inventory_book, products  
- **Unit:** rupees
- **Caveat:** The book figure is what the books believed; counts show it can be off.

```sql
select i.sku, i.book_on_hand_close, p.cost_inr, round(i.book_on_hand_close*p.cost_inr,2) value_inr from inventory_book i join products p on p.sku=i.sku where i.date=(select max(date) from inventory_book) union all select 'TOTAL', sum(i.book_on_hand_close), null, round(sum(i.book_on_hand_close*p.cost_inr),2) from inventory_book i join products p on p.sku=i.sku where i.date=(select max(date) from inventory_book)
```

**June value:**

| sku | book_on_hand_close | cost_inr | value_inr |
|---|---|---|---|
| ATTA-WW-5KG | 63 | 228 | 14,364 |
| ATTA-WW-1KG | 168 | 49.5 | 8,316 |
| ATTA-WW-10KG | 27 | 431 | 11,637 |
| RICE-SM-5KG | 49 | 301 | 14,749 |
| DAL-TOOR-1KG | 13 | 146 | 1,898 |
| OIL-SUN-1L | 20 | 134 | 2,680 |
| SUGAR-1KG | 24 | 42 | 1,008 |
| MILK-TONED-500ML | 95 | 24.7 | 2,346.5 |
| MILK-FC-500ML | 30 | 32.3 | 969 |
| CURD-500G | 94 | 29.5 | 2,773 |
| BREAD-WHITE-400G | 34 | 39 | 1,326 |
| TOTAL | 617 |  | 62,066.5 |

### Stock corrections at cost: warehouse and store

- **Definition:** Atta stock corrections valued at cost: warehouse adjustments, and store count adjustments times each product's single cost; net and gross (ignoring the sign).
- **Formula:** `sum(value); sum(abs(value))`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** dc_stock_adjustments, stock_counts, products  
- **Unit:** rupees
- **Caveat:** Uses the single cost per product; a real cost may differ.

```sql
select 'warehouse' side, round(sum(value_at_cost_inr),2) net_inr, round(sum(abs(value_at_cost_inr)),2) gross_inr from dc_stock_adjustments where sku like 'ATTA%' union all select 'store', round(sum(c.adjustment*p.cost_inr),2), round(sum(abs(c.adjustment*p.cost_inr)),2) from stock_counts c join products p on p.sku=c.sku where c.sku like 'ATTA%'
```

**June value:**

| side | net_inr | gross_inr |
|---|---|---|
| warehouse | 6,672 | 22,512 |
| store | -7,018.5 | 23,522.5 |

### Units lost: written off, and count corrections

- **Definition:** Units written off as damaged or expired, and the stock counts' corrections split into losses and gains. Theft is not recorded as a reason.
- **Formula:** `sum(write-off units) by reason; sum(count adjustment) where < 0 and where > 0`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** write_offs, stock_counts  
- **Unit:** units
- **Caveat:** Theft has no reason code; a count loss may be theft, error or mis-pick, the records cannot say.

```sql
select 'write-off: '||reason kind, sum(units) units from write_offs group by reason union all select 'count correction: losses', sum(adjustment) from stock_counts where adjustment<0 union all select 'count correction: gains', sum(adjustment) from stock_counts where adjustment>0 union all select 'count correction: net', sum(adjustment) from stock_counts
```

**June value:**

| kind | units |
|---|---|
| write-off: damaged | 15 |
| write-off: expired | 489 |
| count correction: losses | -184 |
| count correction: gains | 222 |
| count correction: net | 38 |


## Forecast

### Forecast error (WMAPE vs recorded sales)

- **Definition:** Total absolute gap between forecast and recorded units, divided by recorded units.
- **Formula:** `sum(abs(forecast - sold)) / sum(sold)`
- **Layer:** Knowledge (stand-in; the thing itself is not recorded)
- **Source of definition:** defined in the ontology
- **Reads:** forecasts, daily_sales  
- **Unit:** %
- **Caveat:** Rule 4: a forecast predicts demand, but demand is not recorded (forecast_vs_demand). Scored against recorded sales, it punishes forecasts for empty shelves.

```sql
select round(100.0*sum(abs(f.forecast_units_per_day-s.units_sold))/sum(s.units_sold),1) from forecasts f join daily_sales s on s.date=f.date and s.sku=f.sku
```

**June value:**

28.9

### Forecast bias

- **Definition:** Net over or under forecast relative to recorded units. Positive = forecast above sales.
- **Formula:** `sum(forecast - sold) / sum(sold)`
- **Layer:** Knowledge (stand-in; the thing itself is not recorded)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** forecasts, daily_sales  
- **Unit:** %
- **Caveat:** Same caveat as WMAPE.

```sql
select round(100.0*sum(f.forecast_units_per_day-s.units_sold)/sum(s.units_sold),1) from forecasts f join daily_sales s on s.date=f.date and s.sku=f.sku
```

**June value:**

0.9

### Units auto-ordered by the forecast

- **Definition:** Units the system ordered, per the forecast rows.
- **Formula:** `sum(ordered_units)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** forecasts  
- **Unit:** units


```sql
select sum(ordered_units) from forecasts
```

**June value:**

4,130


## Supply

### Cases ordered

- **Definition:** Cases asked of the warehouse on store orders.
- **Formula:** `sum(store_orders.cases)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** store_orders  
- **Unit:** cases


```sql
select sum(cases) from store_orders
```

**June value:**

689

### Store orders

- **Definition:** Distinct store orders.
- **Formula:** `count(distinct order_id)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** store_orders  
- **Unit:** orders


```sql
select count(distinct order_id) from store_orders
```

**June value:**

24

### Fill rate (in full, by cases)

- **Definition:** For store orders created in the period, cases on the shipping-notice lines for those orders divided by cases ordered.
- **Formula:** `sum(notice cases) / sum(cases ordered), joined on order_id and sku`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** store_orders, shipping_notice_lines  
- **Unit:** %
- **Caveat:** The notice is a copy of the picks: it says what was sent, not what arrived or sat on the right shelf. Notice lines for orders from another period do not count.

```sql
select round(100.0*sum(n.cases)/sum(o.cases),2) from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku
```

**June value:**

99.56

### Pick accuracy (lines in full)

- **Definition:** Share of pick lines where cases confirmed equal cases ordered.
- **Formula:** `count(cases_confirmed = cases_ordered) / count(pick lines)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pick_confirmations  
- **Unit:** %
- **Caveat:** Confirmation is by a scan of the slot label: it shows where the picker stood, not what they took (rule 7).

```sql
select round(100.0*avg(cases_confirmed=cases_ordered),1), count(*) from pick_confirmations
```

**June value:**

| round(100.0*avg(cases_confirmed=cases_ordered),1) | count(*) |
|---|---|
| 97.1 | 70 |

### On-time arrival rate

- **Definition:** Shipments arriving between slot start and slot end.
- **Formula:** `count(arrived_ts between slot_start and slot_end) / count(shipments)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** shipments  
- **Unit:** %


```sql
select sum(arrived_ts>=slot_start and arrived_ts<=slot_end) on_time, count(*) shipments, round(100.0*avg(arrived_ts>=slot_start and arrived_ts<=slot_end),1) pct from shipments
```

**June value:**

| on_time | shipments | pct |
|---|---|---|
| 23 | 25 | 92 |

### OTIF per delivery

- **Definition:** A shipment is OTIF when it arrived in its slot and every pick line of it has cases_confirmed = cases_ordered.
- **Formula:** `count(on time and every line in full) / count(shipments)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** shipments, pick_confirmations  
- **Unit:** %
- **Caveat:** Say which OTIF: per delivery here. A per-line or per-case OTIF is allowed too. Both sides are copies of the DC's own records.

```sql
select sum(ontime and infull) otif, count(*) shipments, round(100.0*avg(ontime and infull),1) pct from (select s.shipment_id, (s.arrived_ts>=s.slot_start and s.arrived_ts<=s.slot_end) ontime, (select min(p.cases_confirmed=p.cases_ordered) from pick_confirmations p where p.shipment_id=s.shipment_id) infull from shipments s)
```

**June value:**

| otif | shipments | pct |
|---|---|---|
| 22 | 25 | 88 |

### OTIF per line

- **Definition:** A pick line counts as OTIF when its shipment arrived in the slot and the line is in full.
- **Formula:** `count(lines on a shipment in slot and in full) / count(lines)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pick_confirmations, shipments  
- **Unit:** %


```sql
select sum(ontime and p.cases_confirmed=p.cases_ordered) good, count(*) lines, round(100.0*avg(ontime and p.cases_confirmed=p.cases_ordered),1) pct from pick_confirmations p join (select shipment_id, (arrived_ts>=slot_start and arrived_ts<=slot_end) ontime from shipments) s on s.shipment_id=p.shipment_id
```

**June value:**

| good | lines | pct |
|---|---|---|
| 63 | 70 | 90 |

### Receipt accuracy

- **Definition:** Share of goods-receipt lines booked as the right item and the units on the notice.
- **Formula:** `count(asn_sku = sku_booked and asn_units = units_booked) / count(lines)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** goods_receipts  
- **Unit:** %
- **Caveat:** Booked by pallet-label scan against the notice: a copy of the notice, so agreement is expected. Check it against the next count (rule 8).

```sql
select round(100.0*avg(asn_sku=sku_booked and asn_units=units_booked),1), count(*) from goods_receipts
```

**June value:**

| round(100.0*avg(asn_sku=sku_booked and asn_units=units_booked),1) | count(*) |
|---|---|
| 100 | 70 |

### Order-to-receipt lead time

- **Definition:** Hours from the store order being created to the receipt of its line at the back door.
- **Formula:** `received_ts - created_ts, joined order to notice line to receipt`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** store_orders, shipping_notice_lines, goods_receipts  
- **Unit:** hours
- **Caveat:** Stops at the back door; shelf time is not recorded (restock_times).

```sql
select round(avg((julianday(r.received_ts)-julianday(o.created_ts))*24),1) from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku join goods_receipts r on r.shipment_id=n.shipment_id and r.line=n.line
```

**June value:**

8.4

### Transit time

- **Definition:** Hours from dispatch to arrival of a truck.
- **Formula:** `arrived_ts - dispatched_ts`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** shipments  
- **Unit:** hours


```sql
select round(avg((julianday(arrived_ts)-julianday(dispatched_ts))*24),2) from shipments
```

**June value:**

1.85

### Pallets per shipment

- **Definition:** Average pallets on a truck.
- **Formula:** `avg(shipments.pallets)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** shipments  
- **Unit:** pallets


```sql
select round(avg(pallets),2), sum(pallets) from shipments
```

**June value:**

| round(avg(pallets),2) | sum(pallets) |
|---|---|
| 1.2 | 30 |

### Shipped weight (case weight)

- **Definition:** Cases shipped times the case weight of the product.
- **Formula:** `sum(notice cases * products.case_kg)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** shipping_notice_lines, products  
- **Unit:** kg
- **Caveat:** case_kg includes packaging; the pack size in kg is in products.pack. The label weight (notice_kg) was never checked: no pallet was weighed.

```sql
select round(sum(n.cases*p.case_kg),1) from shipping_notice_lines n join products p on p.sku=n.sku
```

**June value:**

11,766

### Warehouse stock adjustments

- **Definition:** Units and value at cost of corrections to warehouse stock.
- **Formula:** `sum(units); sum(value_at_cost_inr)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** dc_stock_adjustments  
- **Unit:** units, rupees
- **Caveat:** Mirror-image corrections on lookalike items or neighbouring slots are one event (rule 5).

```sql
select sum(units) units, sum(value_at_cost_inr) value_at_cost from dc_stock_adjustments
```

**June value:**

| units | value_at_cost |
|---|---|
| -96 | 6,672 |

### Implied pallet tare weight

- **Definition:** Notice weight of each pallet minus the weight of the cases on its notice lines (cases times case_kg).
- **Formula:** `pallets.notice_kg - sum(shipping_notice_lines.cases * products.case_kg)`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pallets, shipping_notice_lines, products  
- **Unit:** kg
- **Caveat:** Uses the notice's own lines; the real contents are not recorded.

```sql
select p.sscc, round(p.notice_kg - sum(n.cases*pr.case_kg),1) tare_kg from pallets p join shipping_notice_lines n on n.sscc=p.sscc join products pr on pr.sku=n.sku group by p.sscc order by p.sscc
```

**June value:**

| sscc | tare_kg |
|---|---|
| 029000010000010320 | 22 |
| 029000010000010337 | 22 |
| 029000010000010344 | 22 |
| 029000010000010351 | 22 |
| 029000010000010368 | 22 |
| 029000010000010375 | 22 |
| 029000010000010382 | 22 |
| 029000010000010399 | 22 |
| 029000010000010405 | 22 |
| 029000010000010412 | 22 |
| 029000010000010429 | 22 |
| 029000010000010436 | 22 |
| 029000010000010443 | 22 |
| 029000010000010450 | 22 |
| 029000010000010467 | 22 |
| 029000010000010474 | 22 |
| 029000010000010481 | 22 |
| 029000010000010498 | 22 |
| 029000010000010504 | 22 |
| 029000010000010511 | 22 |
| 029000010000010528 | 22 |
| 029000010000010535 | 22 |
| 029000010000010542 | 22 |
| 029000010000010559 | 22 |
| 029000010000010566 | 22 |
| 029000010000010573 | 22 |
| 029000010000010580 | 22 |
| 029000010000010597 | 22 |
| 029000010000010603 | 22 |
| 029000010000010610 | 22 |


## Payments

### UPI payment attempts

- **Definition:** Attempts to pay by UPI at the till.
- **Formula:** `count(attempts where tender = 'UPI')`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** attempts


```sql
select count(*) from pos_payments where tender='UPI'
```

**June value:**

19,166

### UPI success rate (till view)

- **Definition:** Share of UPI attempts the till marked approved.
- **Formula:** `approved / UPI attempts`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** %
- **Caveat:** A timeout is a question, not a failure (rule 9): UPI's final status decides.

```sql
select round(100.0*avg(till_status='approved'),2) from pos_payments where tender='UPI'
```

**June value:**

95.92

### UPI technical failure rate

- **Definition:** UPI attempts with till status 'failed' or 'failed: no response' divided by all UPI attempts.
- **Formula:** `count(failed + timeout) / UPI attempts`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments  
- **Unit:** %
- **Caveat:** 'declined' is a business decline. Say whether timeouts are included.

```sql
select sum(till_status in ('failed','failed: no response')) tech_failures_incl_timeouts, sum(till_status='failed') excl_timeouts, count(*) attempts, round(100.0*avg(till_status in ('failed','failed: no response')),2) pct_incl, round(100.0*avg(till_status='failed'),2) pct_excl from pos_payments where tender='UPI'
```

**June value:**

| tech_failures_incl_timeouts | excl_timeouts | attempts | pct_incl | pct_excl |
|---|---|---|---|---|
| 193 | 145 | 19,166 | 1.01 | 0.76 |

### UPI business decline rate

- **Definition:** UPI attempts declined, divided by all UPI attempts.
- **Formula:** `count(declined) / UPI attempts`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments  
- **Unit:** %


```sql
select sum(till_status='declined') declined, round(100.0*avg(till_status='declined'),2) pct from pos_payments where tender='UPI'
```

**June value:**

| declined | pct |
|---|---|
| 589 | 3.07 |

### UPI timeout rate

- **Definition:** UPI attempts where the till heard nothing back.
- **Formula:** `count('failed: no response') / UPI attempts`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments  
- **Unit:** %
- **Caveat:** A timeout carries no rrn, so it cannot be joined to the provider's report.

```sql
select sum(till_status='failed: no response') timeouts, round(100.0*avg(till_status='failed: no response'),3) pct from pos_payments where tender='UPI'
```

**June value:**

| timeouts | pct |
|---|---|
| 48 | 0.25 |

### UPI success rate (provider's final status)

- **Definition:** Share of the provider's transactions with final status success.
- **Formula:** `count(status = 'success') / count(transactions)`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** psp_upi_report  
- **Unit:** %
- **Caveat:** The provider's report is the final word on whether the customer was debited (rule 9).

```sql
select status, count(*) n, round(100.0*count(*)/(select count(*) from psp_upi_report),2) pct from psp_upi_report group by status order by n desc
```

**June value:**

| status | n | pct |
|---|---|---|
| success | 18,410 | 96.06 |
| failed | 750 | 3.91 |
| returned | 6 | 0.03 |

### Extra debits

- **Definition:** A provider success whose rrn has no approved till payment: the customer was charged and the till does not know.
- **Formula:** `count(provider success where rrn not in approved till payments)`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** psp_upi_report, pos_payments  
- **Unit:** debits, rupees
- **Caveat:** Until proven otherwise, a customer charged twice (rule 10). The bank's side is not recorded.

```sql
select count(*) n, round(sum(amount_inr),2) rupees from psp_upi_report where status='success' and rrn not in (select rrn from pos_payments where till_status='approved' and rrn is not null)
```

**June value:**

| n | rupees |
|---|---|
| 26 | 13,366.06 |

### Complaints about payments

- **Definition:** Customer complaints, split by kind, with rupees disputed.
- **Formula:** `count(*), sum(amount_inr) group by kind`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** customer_complaints  
- **Unit:** complaints


```sql
select kind, count(*) n, round(sum(amount_inr),2) rupees from customer_complaints group by kind
```

**June value:**

| kind | n | rupees |
|---|---|---|
| charged twice | 23 | 11,301.86 |
| debited but the till said failed | 3 | 667.3 |

### Complaints per 10,000 bills

- **Definition:** Complaints relative to bills.
- **Formula:** `complaints / bills * 10000`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** customer_complaints, pos_payments  
- **Unit:** per 10,000 bills


```sql
select round(10000.0*(select count(*) from customer_complaints)/(select count(distinct bill_id) from pos_payments where till_status='approved'),1)
```

**June value:**

8.6

### Refunds

- **Definition:** UPI refunds sent back, with rupees.
- **Formula:** `count(*), sum(amount_inr)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_refunds  
- **Unit:** refunds, rupees


```sql
select count(*) n, round(sum(amount_inr),2) rupees, sum(completed_ts is not null) completed from upi_refunds
```

**June value:**

| n | rupees | completed |
|---|---|---|
| 23 | 11,301.86 | 23 |

### Refund coverage of extra debits

- **Definition:** Share of extra debits that have a refund.
- **Formula:** `extra debits with a refund / extra debits`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** psp_upi_report, pos_payments, upi_refunds  
- **Unit:** %


```sql
select sum(rrn in (select rrn from upi_refunds)) refunded, count(*) extra_debits, round(100.0*avg(rrn in (select rrn from upi_refunds)),1) pct from psp_upi_report where status='success' and rrn not in (select rrn from pos_payments where till_status='approved' and rrn is not null)
```

**June value:**

| refunded | extra_debits | pct |
|---|---|---|
| 23 | 26 | 88.5 |

### Refund wait (from the extra debit)

- **Definition:** Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
- **Formula:** `completed_ts - psp.status_ts`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** upi_refunds, psp_upi_report  
- **Unit:** days
- **Caveat:** Say which clock. This is the customer's view.

```sql
select (julianday(r.completed_ts)-julianday(p.status_ts)) from upi_refunds r join psp_upi_report p on p.rrn=r.rrn where r.completed_ts is not null
```

**June value:**

median 4.86, max 7.8 (n = 23)

### Refund wait (from the complaint)

- **Definition:** Days from the complaint to the refund's completion: the support view.
- **Formula:** `completed_ts - complaint_ts`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** upi_refunds, customer_complaints  
- **Unit:** days


```sql
select (julianday(r.completed_ts)-julianday(c.complaint_ts)) from upi_refunds r join customer_complaints c on c.rrn=r.rrn where r.completed_ts is not null
```

**June value:**

median 3.0, max 5.0 (n = 23)

### UPI settlement totals

- **Definition:** Gross credited, refunds, merchant discount (MDR) and net, for the month.
- **Formula:** `sum(gross_inr), sum(refunds_inr), sum(mdr_inr), sum(net_inr)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_settlements  
- **Unit:** rupees
- **Caveat:** One row per day; covers 2 to 30 June. The MDR column is 0 in every row of these records, so net = gross - refunds.

```sql
select round(sum(gross_inr),2) gross, round(sum(refunds_inr),2) refunds, round(sum(mdr_inr),2) mdr, round(sum(net_inr),2) net, sum(upi_credits) credits from upi_settlements
```

**June value:**

| gross | refunds | mdr | net | credits |
|---|---|---|---|---|
| 10,798,593.78 | 11,301.86 | 0 | 10,787,291.92 | 18,410 |

### MDR rate

- **Definition:** Merchant discount as a share of gross UPI credited.
- **Formula:** `sum(mdr_inr) / sum(gross_inr)`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_settlements  
- **Unit:** %
- **Caveat:** Zero in these records: no merchant discount was charged on UPI.

```sql
select round(100.0*sum(mdr_inr)/sum(gross_inr),3) from upi_settlements
```

**June value:**

0

### Settlement identity (net = gross - refunds - MDR)

- **Definition:** Days on which the settlement arithmetic holds.
- **Formula:** `count(abs(gross - refunds - mdr - net) < 0.01) / days`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_settlements  
- **Unit:** days
- **Caveat:** A copy: arithmetic on its own row. A check against the provider's report is a better contradiction.

```sql
select sum(abs(gross_inr-refunds_inr-mdr_inr-net_inr)<0.01) ok, count(*) days from upi_settlements
```

**June value:**

| ok | days |
|---|---|
| 29 | 29 |

### Final approved tender after a UPI failure

- **Definition:** For bills where a UPI attempt did not succeed (declined, failed or no response): the tender of the approved payment that ended the bill, counted by tender. Bills with no approved payment would show as none.
- **Formula:** `count(bills with a non-approved UPI attempt) by tender of the approved payment`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** bills
- **Caveat:** Shoppers who left before a bill existed are not recorded. A bill that ends with an approved payment of any tender is not a walk-out.

```sql
select coalesce((select a.tender from pos_payments a where a.bill_id=p.bill_id and a.till_status='approved'),'none (gave up)') final_tender, count(*) bills
from (select distinct bill_id from pos_payments where tender='UPI' and till_status<>'approved') p group by 1 order by 2 desc
```

**June value:**

| final_tender | bills |
|---|---|
| UPI | 370 |
| cash | 268 |
| card | 118 |

### Bills paid with two different methods

- **Definition:** Bills with more than one distinct tender among approved payments, shown beside bills where more than one tender was only attempted.
- **Formula:** `count(bills with >1 distinct approved tender); count(bills with >1 distinct attempted tender)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** bills
- **Caveat:** Every bill has exactly one approved payment, so no bill is paid two ways; a failed attempt followed by another tender is a retry, not a split payment.

```sql
select sum(approved_tenders>1) paid_two_ways, sum(attempted_tenders>1) tried_more_than_one_tender, count(*) bills from
(select bill_id, count(distinct case when till_status='approved' then tender end) approved_tenders, count(distinct tender) attempted_tenders from pos_payments group by bill_id)
```

**June value:**

| paid_two_ways | tried_more_than_one_tender | bills |
|---|---|---|
| 0 | 476 | 30,077 |

### Times a bill was charged (extra debits counted)

- **Definition:** For each bill with extra debits: its approved payment plus the provider successes with no till payment that the refunds table links to the bill by rrn.
- **Formula:** `1 + count(refunded provider successes with no till payment) per bill`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_refunds, psp_upi_report, pos_payments  
- **Unit:** bills
- **Caveat:** Bills are not customers: shopper identity is not recorded. Extra debits with no refund cannot be tied to a bill.

```sql
select r.bill_id, 1+count(*) times_charged from upi_refunds r where r.rrn in (select rrn from psp_upi_report where status='success') and r.rrn not in (select rrn from pos_payments where rrn is not null) group by r.bill_id order by 2 desc, 1
```

**June value:**

| bill_id | times_charged |
|---|---|
| B260620-110032 | 3 |
| B260620-110055 | 3 |
| B260604-140026 | 2 |
| B260605-120088 | 2 |
| B260609-040018 | 2 |
| B260614-100001 | 2 |
| B260618-110082 | 2 |
| B260620-110022 | 2 |
| B260620-110056 | 2 |
| B260620-120002 | 2 |
| B260620-120016 | 2 |
| B260620-120019 | 2 |
| B260620-120037 | 2 |
| B260620-120041 | 2 |
| B260620-120042 | 2 |
| B260620-120045 | 2 |
| B260620-120047 | 2 |
| B260620-120058 | 2 |
| B260620-120072 | 2 |
| B260622-140016 | 2 |
| B260624-090007 | 2 |

### Provider's final status of the UPI timeouts

- **Definition:** The till's 'failed: no response' attempts matched to the provider's rows on the same initiated time and amount (the till has no rrn for them), counted by provider status.
- **Formula:** `count(timeouts) by provider status, matched on ts and amount`
- **Layer:** Ontology (business definition)
- **Source of definition:** defined in the ontology
- **Reads:** pos_payments, psp_upi_report  
- **Unit:** timeouts
- **Caveat:** Matched on time and amount, not rrn; the three bills with two matches are counted once per match.

```sql
select s.status provider_status, count(*) timeouts from pos_payments p join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response' group by 1 order by 2 desc
```

**June value:**

| provider_status | timeouts |
|---|---|
| success | 26 |
| failed | 16 |
| returned | 6 |

### Refund time from request to completion

- **Definition:** Hours from a refund's requested_ts to its completed_ts, median and maximum.
- **Formula:** `median(completed_ts - requested_ts)`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_refunds  
- **Unit:** hours
- **Caveat:** Measured from the request, not from the customer's debit.

```sql
select (julianday(completed_ts)-julianday(requested_ts))*24 from upi_refunds where completed_ts is not null
```

**June value:**

median 72.0, max 120.0 (n = 23)

### Complaint resolution time

- **Definition:** Hours from a complaint's complaint_ts to its resolved_ts, for resolved complaints: median and maximum, and how many were resolved.
- **Formula:** `median(resolved_ts - complaint_ts) where resolved_ts is not null`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** customer_complaints  
- **Unit:** hours


```sql
select (julianday(resolved_ts)-julianday(complaint_ts))*24 from customer_complaints where resolved_ts is not null
```

**June value:**

median 72.0, max 120.0 (n = 26)

### Provider confirmation delay (success rows)

- **Definition:** Seconds from initiated_ts to status_ts on the provider's success rows: median and maximum.
- **Formula:** `median(status_ts - initiated_ts) where status = 'success'`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** psp_upi_report  
- **Unit:** seconds


```sql
select (julianday(status_ts)-julianday(initiated_ts))*86400 from psp_upi_report where status='success'
```

**June value:**

median 0.0, max 97206.0 (n = 18410)

### UPI bills above 2,000 rupees and a 0.4% fee capped at 300

- **Definition:** UPI bills whose approved amount is above 2,000, their takings, and the fee at 0.4% of each bill capped at 300 rupees.
- **Formula:** `count(bills); sum(amount); sum(min(0.4% x amount, 300))`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** rupees
- **Caveat:** The 0.4% rate and the 300 cap come from the question; the records show no fee (mdr_inr is 0.0).

```sql
select count(*) bills, round(sum(amount_inr),2) rupees, round(sum(min(amount_inr*0.004,300)),2) fee_at_0_4pct_capped_300, sum(amount_inr*0.004>300) bills_where_cap_binds from pos_payments where till_status='approved' and tender='UPI' and amount_inr>2000
```

**June value:**

| bills | rupees | fee_at_0_4pct_capped_300 | bills_where_cap_binds |
|---|---|---|---|
| 653 | 1,976,389.91 | 7,905.56 | 0 |

### UPI technical decline rate

- **Definition:** Till UPI attempts that failed, with and without the 'no response' timeouts, as a share of the provider's transactions.
- **Formula:** `failed / provider rows; (failed + timeouts) / provider rows`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments, psp_upi_report  
- **Unit:** percent
- **Caveat:** Which of the two rates is the 'technical decline rate' is the owner's choice; both are shown.

```sql
select (select count(*) from pos_payments where tender='UPI' and till_status='failed') failed, (select count(*) from pos_payments where till_status='failed: no response') timeouts, (select count(*) from psp_upi_report) provider_rows,
 round(100.0*(select count(*) from pos_payments where tender='UPI' and till_status='failed')/(select count(*) from psp_upi_report),2) pct_excluding_timeouts,
 round(100.0*((select count(*) from pos_payments where tender='UPI' and till_status='failed')+(select count(*) from pos_payments where till_status='failed: no response'))/(select count(*) from psp_upi_report),2) pct_including_timeouts
```

**June value:**

| failed | timeouts | provider_rows | pct_excluding_timeouts | pct_including_timeouts |
|---|---|---|---|---|
| 145 | 48 | 19,166 | 0.76 | 1.01 |

### Bills retried by UPI after a decline

- **Definition:** Bills where a declined UPI attempt was followed by another UPI attempt on the same bill.
- **Formula:** `count(distinct bills with a declined UPI attempt followed by a later UPI attempt)`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** bills


```sql
select count(distinct a.bill_id) bills, count(*) declined_attempts_retried from pos_payments a where a.tender='UPI' and a.till_status='declined' and exists (select 1 from pos_payments b where b.bill_id=a.bill_id and b.tender='UPI' and b.attempt>a.attempt)
```

**June value:**

| bills | declined_attempts_retried |
|---|---|
| 301 | 306 |

### Refunds slower than 5 days, counted from the customer's debit

- **Definition:** Refunds whose completion came more than 5 days after the provider debit, with the longest wait, and extra debits with no refund by month end.
- **Formula:** `count(refunds where completed_ts - debit status_ts > 5 days)`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** upi_refunds, psp_upi_report, pos_payments  
- **Unit:** refunds
- **Caveat:** The 5-day rule is applied from the debit; from the request the wait is shorter.

```sql
select count(*) refunds, sum(julianday(r.completed_ts)-julianday(s.status_ts)>5) over_5_days, round(max(julianday(r.completed_ts)-julianday(s.status_ts)),1) longest_days, (select count(*) from psp_upi_report x where x.status='success' and x.rrn not in (select rrn from pos_payments where rrn is not null) and x.rrn not in (select rrn from upi_refunds)) extra_debits_never_refunded from upi_refunds r join psp_upi_report s on s.rrn=r.rrn where r.completed_ts is not null
```

**June value:**

| refunds | over_5_days | longest_days | extra_debits_never_refunded |
|---|---|---|---|
| 23 | 10 | 7.8 | 3 |

### UPI share of approved payments by day

- **Definition:** For each day: UPI approved payments as a share of all approved payments, and the month's overall share.
- **Formula:** `count(approved UPI) / count(approved) per day`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** percent
- **Caveat:** June only: the records hold no payments outside June.

```sql
select substr(ts,1,10) day, count(*) approved, sum(tender='UPI') upi, round(100.0*sum(tender='UPI')/count(*),1) upi_share_pct from pos_payments where till_status='approved' group by 1 union all select 'June overall', count(*), sum(tender='UPI'), round(100.0*sum(tender='UPI')/count(*),1) from pos_payments where till_status='approved'
```

**June value:**

| day | approved | upi | upi_share_pct |
|---|---|---|---|
| 2026-06-01 | 1,299 | 789 | 60.7 |
| 2026-06-02 | 1,089 | 686 | 63 |
| 2026-06-03 | 997 | 624 | 62.6 |
| 2026-06-04 | 974 | 605 | 62.1 |
| 2026-06-05 | 978 | 609 | 62.3 |
| 2026-06-06 | 1,344 | 842 | 62.6 |
| 2026-06-07 | 919 | 574 | 62.5 |
| 2026-06-08 | 808 | 483 | 59.8 |
| 2026-06-09 | 752 | 474 | 63 |
| 2026-06-10 | 1,139 | 711 | 62.4 |
| 2026-06-11 | 967 | 590 | 61 |
| 2026-06-12 | 893 | 527 | 59 |
| 2026-06-13 | 994 | 587 | 59.1 |
| 2026-06-14 | 1,488 | 905 | 60.8 |
| 2026-06-15 | 958 | 564 | 58.9 |
| 2026-06-16 | 1,107 | 637 | 57.5 |
| 2026-06-17 | 890 | 535 | 60.1 |
| 2026-06-18 | 1,195 | 763 | 63.8 |
| 2026-06-19 | 1,338 | 824 | 61.6 |
| 2026-06-20 | 990 | 597 | 60.3 |
| 2026-06-21 | 1,121 | 663 | 59.1 |
| 2026-06-22 | 1,160 | 734 | 63.3 |
| 2026-06-23 | 983 | 630 | 64.1 |
| 2026-06-24 | 1,086 | 612 | 56.4 |
| 2026-06-25 | 938 | 586 | 62.5 |
| 2026-06-26 | 1,375 | 844 | 61.4 |
| 2026-06-27 | 1,039 | 609 | 58.6 |
| 2026-06-28 | 1,256 | 780 | 62.1 |
| June overall | 30,077 | 18,384 | 61.1 |

### UPI timeouts matched to provider rows within 60 seconds on amount

- **Definition:** For each till timeout: how many provider success rows with the same amount started within 60 seconds.
- **Formula:** `count(provider success rows within 60 s with the same amount) per timeout`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments, psp_upi_report  
- **Unit:** timeouts
- **Caveat:** Not one-to-one when any timeout has 0 or 2 or more candidates.

```sql
select n success_candidates, count(*) timeouts from (select p.bill_id||p.attempt id, (select count(*) from psp_upi_report s where s.status='success' and s.amount_inr=p.amount_inr and abs(julianday(s.initiated_ts)-julianday(p.ts))*86400<=60) n from pos_payments p where p.till_status='failed: no response') group by n order by n
```

**June value:**

| success_candidates | timeouts |
|---|---|
| 0 | 12 |
| 1 | 24 |
| 2 | 12 |

### UPI payments started and not finished: till and provider views

- **Definition:** Till attempts that failed or got no response, less the timeouts the provider shows as success; beside the provider's own failed and returned counts.
- **Formula:** `till failed + timeouts - timeouts that succeeded`
- **Layer:** Ontology (business definition)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments, psp_upi_report  
- **Unit:** payments
- **Caveat:** Provider 'failed' includes bank declines the till also logged as declined.

```sql
select (select count(*) from pos_payments where tender='UPI' and till_status='failed') till_failed, (select count(*) from pos_payments where till_status='failed: no response') till_timeouts, (select count(*) from pos_payments p join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response' and s.status='success') timeouts_that_succeeded, (select count(*) from psp_upi_report where status='failed') provider_failed, (select count(*) from psp_upi_report where status='returned') provider_returned
```

**June value:**

| till_failed | till_timeouts | timeouts_that_succeeded | provider_failed | provider_returned |
|---|---|---|---|---|
| 145 | 48 | 26 | 750 | 6 |

### Bills with three or more payment attempts, with the sequence

- **Definition:** Each such bill's attempts in order: tender and till status.
- **Formula:** `group_concat(tender:till_status order by attempt) for bills with 3+ attempts`
- **Layer:** Schema (data model)
- **Source of definition:** proposed here from the recorded columns (owner to confirm)
- **Reads:** pos_payments  
- **Unit:** bills


```sql
select bill_id, count(*) attempts, group_concat(tender||':'||till_status, ' > ') sequence from (select * from pos_payments order by bill_id, cast(attempt as int)) group by bill_id having count(*)>=3 order by attempts desc, bill_id
```

**June value:**

| bill_id | attempts | sequence |
|---|---|---|
| B260620-110032 | 4 | UPI:failed: no response > UPI:failed: no response > UPI:failed: no response > cash:approved |
| B260602-090020 | 3 | UPI:declined > UPI:declined > UPI:approved |
| B260603-120096 | 3 | UPI:failed > UPI:declined > cash:approved |
| B260605-110039 | 3 | UPI:declined > UPI:declined > UPI:approved |
| B260607-010075 | 3 | UPI:declined > UPI:declined > UPI:approved |
| B260607-130002 | 3 | UPI:declined > UPI:failed > cash:approved |
| B260609-030032 | 3 | UPI:declined > UPI:failed: no response > UPI:approved |
| B260609-080039 | 3 | UPI:declined > UPI:failed > UPI:approved |
| B260609-090000 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260609-110054 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260612-100067 | 3 | UPI:failed > UPI:declined > cash:approved |
| B260612-120040 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260615-000056 | 3 | UPI:declined > UPI:declined > UPI:approved |
| B260615-000073 | 3 | UPI:declined > UPI:failed > cash:approved |
| B260618-060025 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260619-080036 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260619-110143 | 3 | UPI:failed > UPI:declined > cash:approved |
| B260620-010048 | 3 | UPI:declined > UPI:declined > cash:approved |
| B260620-030007 | 3 | UPI:declined > UPI:declined > card:approved |
| B260620-110016 | 3 | UPI:declined > UPI:declined > UPI:approved |
| B260620-110055 | 3 | UPI:failed: no response > UPI:failed: no response > cash:approved |
| B260620-120034 | 3 | UPI:failed: no response > UPI:failed: no response > UPI:approved |
| B260620-120041 | 3 | UPI:failed: no response > UPI:failed > cash:approved |
| B260620-120072 | 3 | UPI:declined > UPI:failed: no response > UPI:approved |
| B260625-060004 | 3 | UPI:failed: no response > UPI:declined > cash:approved |


## Not recorded: stand-ins only (knowledge layer)

These cannot be computed from the records. The records support only the stand-in shown.

| Wanted | Why it cannot be computed | Stand-in the records support |
|---|---|---|
| Demand; lost sales; lost value | Demand is not recorded; an empty shelf leaves no sale to count | Recorded sales while on shelf; shelf audits show empty shelves. Any estimate must say how it was made |
| Hours off the shelf | Audits are 11:00 snapshots twice a week | On-shelf availability from audits |
| Shoppers, basket per shopper, repeat rate | No table identifies a customer | Bills and average bill value |
| Real margin | One cost per product; no discounts, wastage or freight | List margin |
| Forecast accuracy vs demand | Demand not recorded | WMAPE against recorded sales |
| Restock time on the shelf | Only receipts at the back door are recorded | Order-to-receipt lead time |
| Why something happened (cause) | No table records reasons beyond the code on the row | The coded reason or trigger where one exists |
| Customer's bank side of a payment | Not in the records | Provider's final status |
| Anything about competitors, weather, other stores, other products, who a person is | Outside the records | None: refuse politely |
