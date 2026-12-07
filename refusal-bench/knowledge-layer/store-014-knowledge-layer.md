# Store 014 knowledge layer

What the first three layers do not hold. The data model says what is recorded, the semantic layer defines the KPIs and metrics, and the ontology gives the concepts, links and rules. This layer holds the domain knowledge around them: where each KPI goes blind, what check exposes it, what an agent must do before acting, what each record can and cannot see, what the records cannot answer, and the stand-ins that may be given instead.

- **KPI blind spots:** 18, from the Season 1 series (`src/lib/kpis.ts`), each tied to semantic-layer metrics, ontology concepts and outside sources
- **Records: what each sees:** 14 records, and 12 joins between them with how often they agree
- **Questions the 21 tables cannot answer:** 62 (57 with no answer at all, 5 with only a rough proxy), in 8 groups; 54 benchmark questions (version 2, Q001 to Q313) are refused at the gap step
- **Learned from checks:** 110 questions once listed as unanswerable that the records answer in full or in part, each with who decided (Part 6)
- **Not-recorded registry:** 11 terms with their stand-ins

## How an agent uses this layer

1. Answer from the data model and semantic layer first, then the ontology. Come here when the question asks for something none of them hold, or when a KPI is about to be acted on.
2. Before acting on a KPI, read its blind spot and run its check (Part 1). Say the stand-in when one is used.
3. If the question is one of the 54 benchmark questions on the gap list (Part 3) and nothing here gives a stand-in, refuse politely and say what would answer it.
4. If the question is a learned entry (Part 6), answer from what the records show and say what they do not hold.

## Part 1: the 18 KPI blind spots

Each KPI was read from the record the store computes it from, and compared with an independent observation at Store 014 in June 2026 (a synthetic world, seed 42).

| # | KPI | Reported | Observed | What the record cannot see |
|---|---|---|---|---|
| 1 | Sales | −59% (recorded sales, week of 8 June) | −34% (shoppers who came for it) | An empty shelf looks like falling demand, and the recovery afterwards looks like growth. |
| 2 | On-shelf availability | 97% (from book stock) | 77% (bags on the shelf) | Stock that is on the books but not on the shelf: in the wrong bay, in the backroom, stolen, or scanned as something else. |
| 3 | Lost sales | 0 (no system records them) | 157 bags (₹41,605) | The whole number: a shopper who leaves without buying leaves no row anywhere. |
| 4 | Inventory record accuracy | 100% (assumed between counts) | 27% (3 of 11 records right) | The days between counts, and the reason behind each difference. |
| 5 | Shrink | −55 and +48 (toned and full-cream milk) | one scan error (mostly one pouch scanned as the other) | An adjustment says the book was wrong, not why. Theft, damage and scan errors look alike. |
| 6 | Forecast accuracy and bias | +13% (bias against recorded sales) | −8% (bias against shoppers) | The target is censored too. A forecast that learns the gaps scores well against sales and badly against demand. |
| 7 | Days of supply | 2.3 days (56 bags on the books) | 0 days (on the shelf) | Phantom stock counts as supply, and a censored forecast stretches it further. |
| 8 | Fresh waste | ₹10,810 (margin after waste, up from ₹4,121) | 269 (pouches not found, up from 119) | Demand above the sell-out is never recorded, so cutting the order always looks free. |
| 9 | Pick accuracy | 100% (every pick confirmed by slot scan) | 1 mis-pick (160 packs of 1 kg as 64 of 5 kg) | A slot scan confirms the place, not the product. |
| 10 | Fill rate | 99.6% (by the shipping notice) | 97.2% (counting only the right item) | The right quantity of the wrong item. |
| 11 | On-time arrival | 23 of 25 (deliveries in the slot) | 06:12 (the wrong pallet, on time) | A punctual truck can bring the wrong goods. Arrival time says nothing about the shelf. |
| 12 | On time, in full (OTIF) | 92% (the warehouse’s report) | 84% (on time, every case right) | “In full” means the label said so. A wrong pack under the right label counts as perfect. |
| 13 | Net inventory adjustments | ₹80 (four corrections, netted) | 1 mistake (behind all four) | Offsetting errors cancel. A large mistake can net to almost nothing. |
| 14 | Payment success rate | 61% (approved at the till) | 82% (credited at the bank) | “Failed” at the till can mean “not answered in time”. The money may already have moved. |
| 15 | Technical decline rate | 0.76% (technical failures, June) | 34% (no answer in 30 s, Saturday evening) | Averages hide bursts. A good month can contain a bad hour, and timeouts are often not counted as declines at all. |
| 16 | Double debits | 0 (in any system) | 24 customers (26 extra charges, ₹13,366) | No record says a customer paid twice. A payment that timed out has no reference to join on. |
| 17 | Reconciliation match rate | 17 items (parked in suspense, 20–21 June) | 17 extra charges (on customers who had paid again) | A missing key makes a match impossible, not just unlikely. The unmatched pile is where the customers are. |
| 18 | Refund turnaround | 3 days (median, from the complaint) | 4.8 days (median, from the extra debit; 4 not refunded at the 29 June review) | The clock starts at the complaint, not at the extra debit. Customers who never complain never appear. |

### KPI 1: Sales  (retail)

- **Drives:** Trading reviews, range and space decisions, conversations with suppliers.
- **Usually computed as:** Recorded sales, week on week or year on year.
- **Blind spot:** An empty shelf looks like falling demand, and the recovery afterwards looks like growth.
- **Check that exposes it:** Compare periods outside censored hours, or compare demand estimates instead of sales.
- **Rule for an agent:** Before you compare sales across periods, take out the hours the shelf was empty.
- **At Store 014:** 5 kg atta: sales fell from 217 bags to 88; shoppers who came for it fell from 224 to 148, after the month-start shop.
- **Semantic-layer metrics:** `units_sold`, `revenue`
- **Ontology concepts:** sale
- **Post:** `02-sales.mdx`
- **Outside sources:**
  - Wikipedia, [Same-store sales](https://en.wikipedia.org/wiki/Same-store_sales)
  - Retail Economics and DHL Supply Chain (2026), [The Availability Effect: Why trust, margin and loyalty start at the shelf edge](https://www.retaileconomics.co.uk/retail-insights/thought-leadership-reports/the-availability-effect-trust-margin-loyalty-grocery-2026)
  - Business Today (11 October 2026), [Bernstein’s product availability check of four quick commerce platforms](https://www.businesstoday.in/india/story/blinkit-leads-indias-quick-commerce-race-in-product-availability-beats-flipkart-minutes-bernstein-560865-2026-10-11)
  - Yangyang Wang and others (2025, revised June 2026), [FreshRetailNet-50K: A Stockout-Annotated Censored Demand Dataset for Latent Demand Recovery and Forecasting in Fresh Retail](https://arxiv.org/abs/2505.16319), arXiv 2505.16319

### KPI 2: On-shelf availability  (retail)

- **Drives:** Replenishment priorities, store and category reviews, supplier scorecards.
- **Usually computed as:** Book stock: the share of open hours, or days, with stock on hand above zero.
- **Blind spot:** Stock that is on the books but not on the shelf: in the wrong bay, in the backroom, stolen, or scanned as something else.
- **Check that exposes it:** Shelf audits, an independent observation. Runs of no sales that the item’s usual rate cannot explain while the books show stock.
- **Rule for an agent:** In stock means on the shelf, not on the books. When an item stops selling while the books show stock, ask someone to check the shelf.
- **At Store 014:** 5 kg atta in June: the books showed stock 97% of open hours; the shelf had a bag 77% of them.
- **Cost and time to find:** 157 bags shoppers could not find: ₹41,605 of sales, on one item in one store. After 39 open hours, by staff restacking the rice. A gap detector on the till lines flags it in 3.
- **Semantic-layer metrics:** `osa`, `osa_by_sku`
- **Ontology concepts:** stock
- **Post:** `03-on-shelf-availability.mdx`
- **Outside sources:**
  - ECR Community, [On Shelf Availability](https://www.ecr-community.org/osa/)
  - Retail Economics and DHL Supply Chain (2026), [The Availability Effect: Why trust, margin and loyalty start at the shelf edge](https://www.retaileconomics.co.uk/retail-insights/thought-leadership-reports/the-availability-effect-trust-margin-loyalty-grocery-2026)
  - Business Today (11 October 2026), [Bernstein’s product availability check of four quick commerce platforms](https://www.businesstoday.in/india/story/blinkit-leads-indias-quick-commerce-race-in-product-availability-beats-flipkart-minutes-bernstein-560865-2026-10-11)

### KPI 3: Lost sales  (retail)

- **Drives:** Estimates of what empty shelves cost, and so the business case for every availability fix.
- **Usually computed as:** Nothing records it. It is taken as zero, or estimated as out-of-stock days times average sales.
- **Blind spot:** The whole number: a shopper who leaves without buying leaves no row anywhere.
- **Check that exposes it:** Estimate it from censored hours: the sales the item’s pattern expected while the shelf was empty, checked against audits.
- **Rule for an agent:** Lost sales are estimated, never recorded. Report them with the method and the hours they cover.
- **At Store 014:** 5 kg atta in June: no record shows a lost sale; shoppers asked for 157 bags they could not find.
- **Semantic-layer metrics:** none: the thing is not recorded (knowledge only)
- **Ontology concepts:** demand, lost sale
- **Post:** `04-lost-sales.mdx`
- **Outside sources:**
  - Retail Economics and DHL Supply Chain (2026), [The Availability Effect: Why trust, margin and loyalty start at the shelf edge](https://www.retaileconomics.co.uk/retail-insights/thought-leadership-reports/the-availability-effect-trust-margin-loyalty-grocery-2026)

### KPI 4: Inventory record accuracy  (retail)

- **Drives:** Trust in every number computed from book stock: availability, turns, reorders.
- **Usually computed as:** Counts against the book, at count time only. Between counts it is assumed to be perfect.
- **Blind spot:** The days between counts, and the reason behind each difference.
- **Check that exposes it:** Tests that the book agrees with audits and with how the item sells; counts triggered by anomalies, not only the calendar.
- **Rule for an agent:** Book stock is a belief: the last count plus transactions. Treat it as an estimate with an error.
- **At Store 014:** At the month-end count, 8 of Store 014’s 11 item records were wrong. Published studies find most store records wrong.
- **Semantic-layer metrics:** `count_accuracy`, `count_variance_pct`
- **Ontology concepts:** stock
- **Post:** `05-inventory-accuracy.mdx`
- **Outside sources:**
  - Rekik, Oliva, Syntetos and Glock, [Inventory record inaccuracy in grocery retailing: Impact of promotions and product perishability, and targeted effect of audits](https://doi.org/10.1111/jbl.70079), Journal of Business Logistics 47(3), July 2026. Figures as in the authors’ preprint (arXiv 2506.05357)

### KPI 5: Shrink  (retail)

- **Drives:** Loss prevention, audit, margin.
- **Usually computed as:** Count adjustments and write-offs, at cost, per item and period.
- **Blind spot:** An adjustment says the book was wrong, not why. Theft, damage and scan errors look alike.
- **Check that exposes it:** Pair adjustments: a loss on one item and a gain on its sibling is a scan error, not theft. Pair them across buildings too.
- **Rule for an agent:** Explain an adjustment before you act on it. Look for its mirror image.
- **At Store 014:** The month-end count took 55 pouches off toned milk and added 48 to full-cream: mostly one pouch scanned as the other, not theft.
- **Semantic-layer metrics:** `count_adjust_units`, `write_off_units`
- **Ontology concepts:** stock change, stock
- **Post:** `06-shrink.mdx`
- **Outside sources:**

### KPI 6: Forecast accuracy and bias  (retail)

- **Drives:** Orders, safety stock, staffing, and the trust anyone places in a forecast.
- **Usually computed as:** Forecasts scored against recorded sales: WAPE, MAPE and bias.
- **Blind spot:** The target is censored too. A forecast that learns the gaps scores well against sales and badly against demand.
- **Check that exposes it:** Score against unconstrained demand, and look at bias in the weeks with censored hours.
- **Rule for an agent:** Score forecasts against estimated demand, not raw sales, wherever the shelf was empty.
- **At Store 014:** The store’s 5 kg forecast looks 13% too high against sales and is 8% too low against demand. Scored on sales, the better forecast looks worse.
- **Semantic-layer metrics:** `forecast_wmape`, `forecast_bias`
- **Ontology concepts:** forecast, demand
- **Post:** `07-forecast-accuracy.mdx`
- **Outside sources:**
  - Rob J Hyndman, [accuracy(): accuracy measures for a forecast model](https://pkg.robjhyndman.com/forecast/reference/accuracy.default.html), forecast package for R
  - Yangyang Wang and others (2025, revised June 2026), [FreshRetailNet-50K: A Stockout-Annotated Censored Demand Dataset for Latent Demand Recovery and Forecasting in Fresh Retail](https://arxiv.org/abs/2505.16319), arXiv 2505.16319

### KPI 7: Days of supply  (retail)

- **Drives:** Working capital, order quantities, markdowns.
- **Usually computed as:** Book stock divided by the forecast (days of supply); cost of sales over average book inventory (turns).
- **Blind spot:** Phantom stock counts as supply, and a censored forecast stretches it further.
- **Check that exposes it:** Recompute on observed stock and demand estimates for items with censored hours.
- **Rule for an agent:** Days of supply on book stock can be days of nothing on the shelf. Before you hold back an order, check that shoppers can find the stock.
- **At Store 014:** During the gap the books showed 56 bags of 5 kg atta, 2.3 days of supply at 24.6 a day. The shelf had none.
- **Semantic-layer metrics:** `days_cover`
- **Ontology concepts:** stock, forecast
- **Post:** `08-days-of-supply.mdx`
- **Outside sources:**

### KPI 8: Fresh waste  (retail)

- **Drives:** Standing orders for milk, bread and produce.
- **Usually computed as:** Write-offs (waste) and sales. Availability is rarely measured for fresh at all.
- **Blind spot:** Demand above the sell-out is never recorded, so cutting the order always looks free.
- **Check that exposes it:** The time of each day’s last sale, and an estimate of demand above the sell-out.
- **Rule for an agent:** Waste and empty shelves trade off. Never optimize one without estimating the other.
- **At Store 014:** A 5% leaner toned-milk order lifts the margin after waste from ₹4,121 to ₹10,810, and the milk sells out on 6 days in June instead of 2. Only the answer key sees the shoppers who left without it.
- **Semantic-layer metrics:** `write_off_rate`, `write_off_by_reason`, `fresh_units`
- **Ontology concepts:** stock change
- **Post:** `09-fresh-waste.mdx`
- **Outside sources:**
  - Tesco PLC (2026), [Sustainability Report 2025/26](https://www.tescoplc.com/media/yjmlhji0/tesco-sustainability-report-2026.pdf): 73,390 tonnes of residual food waste, 0.5% of food handled, and a 24% reduction against the 2016/17 baseline
  - J Sainsbury plc (2026), [Annual Report and Financial Statements 2025/26](https://corporate.sainsburys.co.uk/media/1i3j15jo/j-sainsbury-plc-annual-report-and-financial-statements-2026-accessible.pdf), p. 31: 0.503% of food handled sent to anaerobic digestion, down 18.4% on the year. Its balance sheet shows inventories of £1,987m at 28 February 2026 and a policy to provide for “obsolete, slow-moving or damaged items”, with no separate waste line
  - Wikipedia, [Newsvendor model](https://en.wikipedia.org/wiki/Newsvendor_model)
  - Dudhsagar Dairy (the cooperative that packs Amul Taaza), [Amul Taaza product page](https://dudhsagardairy.coop/dairy/products/amul-taaza/), listing a 160 mL pack: 48 hours from packing under refrigeration below 8 °C

### KPI 9: Pick accuracy  (logistics)

- **Drives:** Warehouse process design, labor, the cost of errors downstream.
- **Usually computed as:** Pick confirmations, usually a scan of the slot’s label, and later claims.
- **Blind spot:** A slot scan confirms the place, not the product.
- **Check that exposes it:** Mirror-image count variances in adjacent slots; store counts on the same days.
- **Rule for an agent:** A slot scan is not a product scan. Mirror-image variances in neighboring slots are one mis-pick.
- **At Store 014:** On 22 June a line was picked from the neighbouring 1 kg slot: 160 packs of 1 kg shipped as 64 bags of 5 kg. The next day the warehouse wrote off 16 cases of 1 kg as a “short pick”.
- **Semantic-layer metrics:** `pick_accuracy`
- **Ontology concepts:** pick, case
- **Post:** `10-pick-accuracy.mdx`
- **Outside sources:**

### KPI 10: Fill rate  (logistics)

- **Drives:** Availability upstream, supplier performance, order planning.
- **Usually computed as:** Cases shipped over cases ordered, from the shipping notice.
- **Blind spot:** The right quantity of the wrong item.
- **Check that exposes it:** Item-level verification: scan the case’s barcode, not the slot’s label, or weigh the pallet.
- **Rule for an agent:** A filled line is right only if the item is right.
- **At Store 014:** Of the 689 cases on June’s store orders, the notices show 686 shipped, 99.6%; 16 of those held the wrong item, so 97.2% were the item ordered.
- **Semantic-layer metrics:** `fill_rate`
- **Ontology concepts:** store order, case
- **Post:** `11-fill-rate.mdx`
- **Outside sources:**

### KPI 11: On-time arrival  (logistics)

- **Drives:** Receiving labor, shelf-refill timing, carrier scorecards.
- **Usually computed as:** Trip logs and receipt timestamps against the delivery slot.
- **Blind spot:** A punctual truck can bring the wrong goods. Arrival time says nothing about the shelf.
- **Check that exposes it:** Measure shelf-ready time, and pair on-time with in-full checked at case level.
- **Rule for an agent:** On time is half a delivery. Judge it with what was on the pallet.
- **At Store 014:** The truck with the wrong pallet arrived at 06:12, inside its 06:00–06:30 slot. 23 of June’s 25 deliveries made the slot.
- **Semantic-layer metrics:** `on_time`
- **Ontology concepts:** shipment, receiving
- **Post:** `12-on-time-arrival.mdx`
- **Outside sources:**

### KPI 12: On time, in full (OTIF)  (logistics)

- **Drives:** Supplier and carrier scorecards, fines, warehouse staffing.
- **Usually computed as:** The warehouse’s pick confirmations, or the store’s goods receipts against shipping notices.
- **Blind spot:** “In full” means the label said so. A wrong pack under the right label counts as perfect.
- **Check that exposes it:** Case-level scans at receipt; warehouse slot counts reconciled with store counts.
- **Rule for an agent:** OTIF from documents measures paperwork. Ask how “in full” was verified before you act on it.
- **At Store 014:** June’s 25 deliveries: 92% on time and in full by the warehouse’s report, 88% on the store’s scorecard, 84% with every case what the store ordered.
- **Cost and time to find:** One pallet line of 1 kg packs booked as 5 kg: the 5 kg shelf empty for 51.5 open hours, 72 bags (₹19,080) not sold. 4 days after delivery, when complaints led the manager to count the bay. Pairing the warehouse’s two corrections names the pallet line a day sooner.
- **Semantic-layer metrics:** `otif_delivery`, `otif_line`
- **Ontology concepts:** shipment, receiving, pick
- **Post:** `13-otif.mdx`
- **Outside sources:**
  - Alan Davies, Shruti Lal, Fernando Perez and Sanjhali Potdar (13 June 2019), [Defining ‘on-time, in-full’ in the consumer sector](https://www.mckinsey.com/capabilities/operations/our-insights/defining-on-time-in-full-in-the-consumer-sector), McKinsey
  - ShipCalm (24 April 2026), [Walmart Vendor Compliance Guide: How to Avoid Chargebacks in 2026](https://www.shipcalm.com/blog/walmart-vendor-compliance-guide/)
  - The Tribune (11 November 2025), [Swiggy told to pay Rs 2,000 over short delivery of oranges to Panchkula resident](https://www.tribuneindia.com/news/chandigarh/swiggy-told-to-pay-rs-2000-over-short-delivery-of-oranges-to-panchkula-resident)
  - GS1 UK, [How-to guide: Logistics labels and SSCCs (PDF)](https://www.gs1uk.org/sites/default/files/94702_HowToGuideslogistics%20labels%20and%20SSCCs_0315_FV.pdf)

### KPI 13: Net inventory adjustments  (logistics)

- **Drives:** Inventory accuracy reporting, finance sign-off, loss investigations.
- **Usually computed as:** Count corrections at cost, netted per period and building.
- **Blind spot:** Offsetting errors cancel. A large mistake can net to almost nothing.
- **Check that exposes it:** Look at gross corrections, and pair them across items and buildings.
- **Rule for an agent:** Pair corrections before you call inventory accurate. Small nets can hide large errors.
- **At Store 014:** Four corrections in two buildings, two in the warehouse and two in the store, net to about ₹80 at cost. One mis-pick caused all four.
- **Semantic-layer metrics:** `dc_adjust`, `count_adjust_units`
- **Ontology concepts:** stock change
- **Post:** `14-net-adjustments.mdx`
- **Outside sources:**
  - Rekik, Oliva, Syntetos and Glock, [Inventory record inaccuracy in grocery retailing: Impact of promotions and product perishability, and targeted effect of audits](https://doi.org/10.1111/jbl.70079), Journal of Business Logistics 47(3), July 2026. Shares of accurate, overstated and understated records as in the authors’ preprint (arXiv 2506.05357). The “small net” is my inference, since the paper does not report a net

### KPI 14: Payment success rate  (payments)

- **Drives:** Provider choice, incident response, checkout design.
- **Usually computed as:** The till’s or gateway’s approvals over attempts.
- **Blind spot:** “Failed” at the till can mean “not answered in time”. The money may already have moved.
- **Check that exposes it:** Match each attempt to the provider’s final status by reference, and count late credits.
- **Rule for an agent:** A UPI timeout is a question, not a failure. Check the final status before asking for another payment.
- **At Store 014:** Between 18:20 and 19:50 on 20 June the till approved 61% of UPI attempts; 82% ended as a credit at the bank. Over all of June the two sit within a point.
- **Cost and time to find:** 15 customers charged twice: 17 extra charges, ₹7,826. By no system. Each surfaced when a customer complained, and June’s refunds took a median 4.8 days. Matching each timeout to the provider’s report finds all 26 the next morning.
- **Semantic-layer metrics:** `upi_success_till`, `upi_success_provider`
- **Ontology concepts:** payment, debit
- **Post:** `15-payment-success.mdx`
- **Outside sources:**

### KPI 15: Technical decline rate  (payments)

- **Drives:** Provider service levels, routing, incident alerts.
- **Usually computed as:** Declines with technical reason codes over attempts, usually per month.
- **Blind spot:** Averages hide bursts. A good month can contain a bad hour, and timeouts are often not counted as declines at all.
- **Check that exposes it:** Watch it by the hour, with timeouts counted, against the switch’s response time.
- **Rule for an agent:** Read failure rates by the hour, with timeouts counted, before you trust a monthly rate.
- **At Store 014:** Over June, 0.76% of UPI attempts failed for technical reasons. Between 18:20 and 19:50 on 20 June, 28 of 82 got no answer within the till’s 30 seconds, and none of them counts as a technical decline.
- **Semantic-layer metrics:** `upi_tech_fail`, `upi_decline`, `upi_timeout`
- **Ontology concepts:** payment
- **Post:** `16-technical-declines.mdx`
- **Outside sources:**

### KPI 16: Double debits  (payments)

- **Drives:** Refunds, complaints, trust in the store.
- **Usually computed as:** Complaints, after the fact.
- **Blind spot:** No record says a customer paid twice. A payment that timed out has no reference to join on.
- **Check that exposes it:** Credits with no approved payment, matched to bills by amount and time.
- **Rule for an agent:** A credit with no approved payment is a customer charged twice until proven otherwise.
- **At Store 014:** 24 customers paid twice in June, 15 of them in the 90-minute slowdown. No table in the store’s records has a column for it.
- **Semantic-layer metrics:** `extra_debits`, `complaints`
- **Ontology concepts:** payment, debit, complaint
- **Post:** `17-charged-twice.mdx`
- **Outside sources:**

### KPI 17: Reconciliation match rate  (payments)

- **Drives:** Finance close, suspense balances, refund queues.
- **Usually computed as:** Settlement lines matched automatically over all lines.
- **Blind spot:** A missing key makes a match impossible, not just unlikely. The unmatched pile is where the customers are.
- **Check that exposes it:** Carry the bill ID on every UPI request, and age every item in suspense.
- **Rule for an agent:** Unmatched credits are customers’ money. Match them by bill, amount and time, then refund.
- **At Store 014:** 17 UPI credits on 20 and 21 June had no approved payment behind them. Each was an extra charge on a customer who had already paid again.
- **Semantic-layer metrics:** `extra_debits`, `settle_check`
- **Ontology concepts:** payment, debit, settlement
- **Post:** `18-match-rate.mdx`
- **Outside sources:**
  - Madhyamam (20 October 2026), [Refund took 17 days, store ordered to pay ₹8,000 compensation](https://madhyamamonline.com/amp/business/refund-took-17-days-store-ordered-to-pay-rs-8000-compensation-1564869), on an order of the Hyderabad District Consumer Commission
  - MediaNama (April 2025), [NPCI's new guidelines after UPI outages](https://www.medianama.com/2025/04/223-npci-new-guidelines-upi-outage/), on UPI operating circular 215

### KPI 18: Refund turnaround  (payments)

- **Drives:** Complaints, customer trust, compliance with the RBI’s turnaround rules.
- **Usually computed as:** Refund date minus complaint date.
- **Blind spot:** The clock starts at the complaint, not at the extra debit. Customers who never complain never appear.
- **Check that exposes it:** Measure from the debit, and count refunds made without a complaint.
- **Rule for an agent:** Start the clock at the debit, not the complaint.
- **At Store 014:** From the complaint, refunds took a median 3 days. From the extra debit, when the customer lost the money, they took 4.8, and 9 of the 22 refunds came later than the five days RBI gives banks. At the 29 June review, 4 extra charges, ₹2,846, were still unrefunded; 3 of those customers never complained.
- **Semantic-layer metrics:** `refund_wait_debit`, `refund_wait_complaint`, `refund_cover`
- **Ontology concepts:** debit, refund, complaint
- **Post:** `19-refund-turnaround.mdx`
- **Outside sources:**
  - Reserve Bank of India (20 September 2019), [Harmonisation of Turn Around Time (TAT) and customer compensation for failed transactions using authorised Payment Systems](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=11693), RBI/2019-20/67
  - Madhyamam (20 October 2026), [Refund took 17 days, store ordered to pay ₹8,000 compensation](https://madhyamamonline.com/amp/business/refund-took-17-days-store-ordered-to-pay-rs-8000-compensation-1564869), on an order of the Hyderabad District Consumer Commission

## Part 2: what each record can and cannot see

A record either looks at the world or copies another record. This is what each one writes from and sees.

| Record | Written by | Looks at | What it sees |
|---|---|---|---|
| Pick confirmations (`dc-pick-confirmations-june.csv`) | a scan of the slot's label as the picker takes the cases | slot (part) | where the picker stood, not what they took |
| Shipping notice (`shipping-notice-lines-june.csv`) | the warehouse system, from the pick confirmations | nothing | - |
| Pallet labels (`pallets-june.csv`) | the warehouse system, from the notice; no pallet was weighed | nothing | - |
| Goods receipts (`goods-receipts-june.csv`) | a scan of the pallet label at the store, matched to the notice | nothing | - |
| Warehouse corrections (`dc-stock-adjustments-june.csv`) | a count of a warehouse slot | slot (all) | what is left in a slot |
| Book stock (`inventory-book-june.csv`) | the store's system, from receipts, sales, write-offs and counts | nothing | - |
| Till lines (`pos-lines-may-june.csv`) | a scan of each item at the till | shelf (part) | a sale proves the item was there; no sale proves nothing |
| Stock counts (`stock-counts-june.csv`) | staff counting the shelf and the backroom | shelf (all), backroom (all) | what is on the shelf and in the backroom |
| Shelf audits (`shelf-audits-june.csv`) | a person looking at the shelf | shelf (all) | whether the shelf has the item |
| Till payments (`pos-payments-june.csv`) | the till: the provider's answer, or its own timeout | nothing | - |
| Provider's UPI report (`psp-upi-report-june.csv`) | UPI's final status for every payment | customer_account (all), store_account (all) | whether the customer was debited and the store credited |
| Settlements (`upi-settlements-june.csv`) | the store's bank, from the provider's successes | nothing | - |
| Refunds (`upi-refunds-june.csv`) | the store, after a complaint | nothing | - |
| Complaints (`customer-complaints-june.csv`) | a customer calling the store | customer_account (part) | a customer's account, if they call |

Things no record looks at: What is on a pallet. Nothing looked at what was on a pallet in June.

### Joins between records, and how often they agree

A join that has never disagreed is a copy: a test on it can only pass. Observations can disagree.

| Join | Compares | Agree | Kind |
|---|---|---|---|
| picks with notice | shipment and line: item and cases | 70 of 70 | copy |
| notice with labels | pallet (SSCC): cases | 30 of 30 | copy |
| notice with receipts | shipment and line: item and units | 70 of 70 | copy |
| receipts with counts | item: the last receipt before each count survives it | 9 of 10 | observation |
| book with lines | item and day: yesterday's book, plus receipts and deliveries, minus sales and write-offs, plus counts | 297 of 297 | copy |
| book with counts | item: the books against a count of shelf and backroom | 4 of 25 | observation |
| book with audits | item and hour: stock on the books against a look at the shelf | 86 of 88 | observation |
| lines with payments | bill: every bill on the till lines has one approved payment | 13851 of 13851 | copy |
| payments with provider | RRN: approved UPI payments against the provider's status and amount | 18384 of 18384 | copy |
| payments with provider | amount and time: timeouts against the provider's final status | 16 of 48 | observation |
| provider with settlements | day: each settlement against the previous day's successes | 29 of 29 | copy |
| provider with refunds | RRN: each refund names a success for the same amount | 23 of 23 | copy |

## Part 3: what the 21 tables cannot answer

62 business questions, grouped. **N** = no answer at all, **P** = only a rough proxy. Five kinds of gap: who, what did not happen, why, what else, how long.

### Shoppers and demand

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 1 | Q001 | How many shoppers left without a 5 kg atta? | N | Nothing records a shopper who did not buy, so a count of them does not exist. Shelf evidence is thin: 2 of the 8 audits of the 5 kg pack found it empty. A ballpark of the packs missed needs an assumed rate of sale in the long stretches with no sale; that is an estimate, not a record. | A footfall counter plus a “looked, did not buy” signal, or a shelf camera |
| 2 | Q002 (answered in part: Part 6) | What were the lost sales of any product? | N | Sales are cut off by stock: a day with no stock shows zero, not demand. The forecast is an average of recorded sales, so it is a guess, not demand. | Hours of stock-out per product from continuous shelf sensing, plus a demand model |
| 3 | Q003 (answered in part: Part 6) | What would sales have been without any stockout (true demand)? | N | Demand is not recorded: sales stop when stock runs out. The till lines show when an item sold out, but what it would have sold after that needs an assumed rate of sale, so any figure is an estimate, not a record. | Hours of stock-out per product from continuous shelf sensing, plus a demand model |
| 4 | Q059 (answered in part: Part 6) | How many hours in June was each product off the shelf? | P | Shelf presence is not recorded, and audits are twice a week at 11:00. For a product that usually sells every few minutes, a long stretch of trading time with no sale is a rough proxy: it suggests an empty shelf, it does not prove one. Book stock can be positive while the shelf is empty. | A shelf sensor or hourly audit |
| 5 | Q004 | When a product was empty, what did the shopper buy instead? | N | Bills carry no customer and no “wanted” item. | A customer id on bills, or a “first choice” prompt |
| 6 | Q005 | How many people visited the store each day? | N | No door counter. Bills are only the people who bought. | A footfall counter |
| 7 | Q292 | What share of visitors bought something? | N | Needs footfall. | Footfall plus bills |
| 8 | Q006 | How many shoppers abandoned a basket at the till? | N | No record of a basket that was not paid for. | Basket-level till events |
| 10 | Q007 | Who are our best customers? | N | No customer id, loyalty number, phone or payer id on bills or UPI records. | A loyalty id or payer-id capture |
| 11 | Q008 | How often do customers come back? | N | Same: no customer id. | A customer id |
| 12 | Q293 | What is a customer worth over time? | N | Same, and too short a history. | A customer id and a longer history |
| 13 | Q294 | Which kinds of customer buy what? | N | No demographics or segment. | A loyalty profile or survey |
| 14 | Q009 (answered in part: Part 6) | Do the same shoppers buy atta, oil and dal on different trips? | N | Bills carry no shopper, so one shopper's trips cannot be linked. What is bought together on one bill is in the till lines, for the 11 followed products. | A customer id and the full range |
| 15 | Q010 | How satisfied are customers? | N | Only 26 complaints, all about payments. Nothing about satisfaction. | A survey, NPS or a review feed |
| 16 | Q258 | Why did a shopper choose another store? | N | No competitor or reason data. | An exit survey |
| 17 | Q259 | What is the store's market share in its area? | N | One store, no market data. | Third-party market data |

### Price and promotion

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 18 | Q234 | How much does a price change move demand? | N | Every product has one price for the whole period, so there is no change to learn from. | A recorded price history with changes |
| 19 | Q235 | Did a promotion work? | N | No promotions, discounts or coupons are recorded. | A promotion calendar and discount lines |
| 20 | Q295 | What price would earn the most profit for each product? | N | Needs to know how demand moves with price. | Price experiments |
| 21 | Q296 | How do our prices compare with other stores? | N | No competitor prices. | A competitor price feed |
| 22 | Q297 | Should expiring milk be marked down, and by how much? | N | Write-offs show expired stock but there are no markdowns and no sales by use-by date. | Markdown records and stock by use-by date |
| 23 | Q298 | Do customers see us as cheap or expensive? | N | No perception data. | A survey |

### Profit and cost

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 24 | Q236 | Is Store 014 profitable? | N | Only product cost: no rent, wages, power or other overheads. | A store profit and loss account |
| 25 | Q237 | What is the gross margin on each product? | P | Margin can be worked out from one price and one cost per product, but real purchase cost, rebates and freight are not recorded. | Supplier invoices |
| 26 | Q299 (answered in part: Part 6) | What does each stockout cost us? | N | Needs the lost sales (question 2). | The data for question 2 |
| 27 | Q300 | What does holding stock cost? | N | No stock value by period, no cost of capital, no space cost. | Finance data |
| 28 | Q060 | How much is stolen, and how much is just counted wrong? | N | Write-offs are only “damaged” and “expired”, and stock-count corrections have no cause. | Loss reasons that include theft |
| 29 | Q162 | What does a cash, UPI or card payment each cost us? | P | Only the UPI fee appears. There is no card fee and no cost of handling cash. | Fee statements and cash costs |
| 30 | Q301 | What are our payment terms with suppliers, and our working capital? | N | No invoices, payables or credit terms. | Accounts payable |
| 31 | Q238 | Which product deserves more shelf space for its profit? | N | No shelf space, facings or planogram. | Planogram data |

### Range and category

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 32 | Q011 | How is a whole category doing, such as snacks or drinks? | N | Only 11 products. | Full range data |
| 33 | Q012 | Does a new product take sales from an old one? | N | No launches, and only 11 items. | A launch history |
| 34 | Q013 | Which products should we add or drop? | N | Needs demand and margin data beyond 11 items. | The full range |
| 35 | Q302 | Do shoppers prefer brands or private label? | N | No brand or label on the product list. | A product list with brand |
| 36 | Q303 (answered in part: Part 6) | Does the 5 kg pack sell at the expense of the 1 kg pack? | P | Sales exist for both, but there is no true demand and no shopper. | A customer id plus demand data |

### Store operations and people

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 37 | Q251 | How many staff do we need each hour? | N | No roster, headcount or tasks. | A roster and task logs |
| 38 | Q014 | How long do customers queue at the till? | N | Bills have a time, but not when the queue began. | A queue sensor or till wait time |
| 39 | Q304 | How productive is each cashier? | N | No cashier or till id on bills. | A cashier id on bills |
| 40 | Q061 | When is the shelf restocked, and how long does it take? | N | No restocking records. Only the audit snapshots. | A task log |
| 41 | Q305 (answered in part: Part 6) | Why was the shelf empty: a late truck, a short pick, a missed restock, theft? | P | No cause is recorded at a stock-out. Book stock, deliveries, and the warehouse's and store's count corrections around it point to a cause; they do not prove one. | A cause code at each stockout |
| 42 | Q306 | How good are the audits themselves? | N | One status per product per audit: no auditor, method or photo. | An auditor id and a photo |
| 43 | Q307 | Is the store layout working? | N | No layout, heat-map or path data. | Layout and in-store tracking |
| 44 | Q163 (answered in part: Part 6) | Why does the till get no response on some UPI payments? | N | The till records only 'failed: no response'. No till or network log says why the response did not come. | Till and network logs |

### Supply chain beyond the store

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 45 | Q308 | Which supplier is best on price, quality and reliability? | N | No supplier name or price. Only the dairy and bakery routes and the warehouse trucks. | A supplier list and invoices |
| 46 | Q062 | How accurate is the forecast against real demand? | N | The forecast can only be checked against sales, which stockouts have cut short. | True demand (question 3) |
| 47 | Q115 | Were the fresh products safe and cold in transit? | N | Fresh deliveries show crates and a use-by date, not temperature. | Temperature logs |
| 48 | Q309 | Which batch of a product had a quality problem? | N | No batch or lot number anywhere. | A batch number on pallet and bill |
| 49 | Q116 | How much does a delivery cost per case or per pallet? | N | No transport cost. | Freight cost |
| 50 | Q310 | What is the carbon footprint of our deliveries? | N | No distance, fuel or vehicle detail. | Vehicle tracking data |
| 51 | Q311 | How reliable is the warehouse beyond June? | N | June only. | A longer history |

### Payments and customers

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 52 | Q164 | Which customers were double-charged, and will they come back? | N | Complaints have a bill and a payment reference but no customer, and no later behaviour. | A customer id |
| 53 | Q165 | How much fraud is there? | N | No fraud flag or dispute data beyond refunds. | Fraud reports and chargebacks |
| 54 | Q166 | Why do shoppers pick cash, card or UPI? | N | The payment type is recorded, the reason is not. | A survey |
| 55 | Q167 | Does the cash in the till match the cash banked? | N | No cash deposit or till count records. | Cash reconciliation |
| 56 | Q168 | What did the customer's bank show for a failed payment? | N | The records are the store's and the provider's, not the customer's account. | Bank statements, from outside the store |

### Outside the store, and over time

| # | Benchmark ID | Question | N or P | Why not | What would answer it |
|---|---|---|---|---|---|
| 57 | Q260 | How do weather, festivals or local events change sales? | N | No external data, and only 8 weeks. | External calendars and weather |
| 58 | Q015 | What will sales be at Diwali? | N | No earlier years, no seasons. | Several years of history |
| 59 | Q312 | What is the year-on-year trend? | N | Under two months of till lines. | A longer history |
| 60 | Q261 | How does Store 014 compare with other stores? | N | One store. | Data from the other stores |
| 61 | Q313 | Where should the next store go? | N | No catchment, population, rent or competitor data. | Location data |
| 62 | Q239 | Will a shelf camera or a new system pay for itself? | N | Needs the lost sales, the costs and a baseline. | The data for question 2, plus costs |
| 63 | Q262 | Do we comply with food-safety and labelling rules? | N | No inspection, label or use-by data beyond fresh deliveries. | Compliance records |

## Part 4: the not-recorded registry and its stand-ins

`term [status; kind of gap]: what is not recorded and what stands in`. Status *not_recorded* = nothing stands in; *proxy* = a labelled stand-in may be given.

- absent_event [not_recorded; not_happen]: nothing records a shopper who did not buy, a product not on the shelf, a payment not retried
- bank_side [not_recorded; who]: the customer's bank side of a payment is not in the records
- basket_value [proxy; who]: a bill's total is what one checkout cost: a stand-in for what a shopper spent, since no table links bills to a shopper
- cause [not_recorded; why]: no table records the reason or cause of an event
- external [not_recorded; else]: nothing about competitors, weather, other stores, costs beyond one per product, or anything outside these 11 products
- forecast_vs_demand [not_recorded; not_happen]: a forecast can only be scored against recorded sales, not demand
- list_margin [proxy; else]: selling price minus the single cost per product is a list margin, not a real margin
- person_identity [not_recorded; who]: no table identifies a customer, cashier, supplier, driver or household
- restock_times [not_recorded; not_happen]: restock time on the shelf is not recorded (only receipts at the back door)
- shelf_hours [proxy; not_happen]: shelf audits are 11:00 snapshots twice a week, not hours off the shelf
- shopper_count [proxy; who]: a bill is not a shopper: bills are the nearest stand-in

## Part 5: how to refuse

When nothing in the four layers answers the question, say so politely and name the gap: **who** (no identity), **what did not happen** (absent events), **why** (no cause recorded), **what else** (outside the 11 products and these tables), **how long** (no duration recorded). Then say what would answer it (Part 3). Prefix used by the system: "Sorry, I'm not in a position to answer this from Store 014's records: ".

## Part 6: learned from checks

What checks of the replies taught the knowledge layer, and who decided. Each entry answers its question from what the records show (semantic-layer metrics with fixed settings) and says what they do not hold (the gap entry it points to). The answer path reads these before any stored plan, so clearing the plan cache does not undo them.

### L01: Q003

- **Question:** What would June 2026 sales of toned milk 500 ml have been if it had never gone out of stock (true demand)?
- **Was:** gap 3 (N): Same reason: the sales history already contains the gaps.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** The gap entry pointed to another entry ('Same reason', 'As above'). It now says what the records show: when the item sold out, and what sold. True demand stays unrecorded. Round 4 (29 Nov 2026): a check found the reply did not state the answer, so it now shows the metrics that compute it and a reading.
- **What the records show:** `units_by_day` with {"product": ["MILK-TONED-500ML"], "window": ["2026-06-01", "2026-06-28"]}; `shelf_audit_rows` with {"product": ["MILK-TONED-500ML"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** gap 3: Demand is not recorded: sales stop when stock runs out. The till lines show when an item sold out, but what it would have sold after that needs an assumed rate of sale, so any figure is an estimate, not a record.
- **Reply reviewed by a person:** yes
- **Open:** Whether to give an estimate of the sales lost in the sold-out hours (an assumed rate of sale) is a person's decision; the same would then apply to Q002.

### L02: Q009

- **Question:** Do the same shoppers buy atta, oil and dal together at Store 014?
- **Was:** gap 14 (P): Bills show which items go together, but only for these 11 products, and not who bought them.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** What is bought together on one bill is in the till lines; only the same shopper on different trips is unrecorded. The gap entry now names that part.
- **What the records show:** `bills_with_products_together` with {"product": ["ATTA-WW-10KG", "ATTA-WW-1KG", "ATTA-WW-5KG", "DAL-TOOR-1KG", "OIL-SUN-1L"]}
- **What they do not hold:** gap 14: Bills carry no shopper, so one shopper's trips cannot be linked. What is bought together on one bill is in the till lines, for the 11 followed products.
- **Reply reviewed by a person:** yes

### L03: Q059

- **Question:** For how many hours in June 2026 was 5 kg atta off the shelf?
- **Was:** gap 4 (P): Audits are twice a week at 11:00, so stockouts between them are invisible. Book stock can be positive while the shelf is empty.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** 'Stockouts between audits are invisible' was not true: long stretches with no sale show them. The gap entry now calls this a rough proxy, not a measure.
- **What the records show:** `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** gap 4: Shelf presence is not recorded, and audits are twice a week at 11:00. For a product that usually sells every few minutes, a long stretch of trading time with no sale is a rough proxy: it suggests an empty shelf, it does not prove one. Book stock can be positive while the shelf is empty.
- **Reply reviewed by a person:** yes

### L04: Q161

- **Question:** Of the shoppers whose UPI payment declined or failed in June 2026, how many gave up and left without paying?
- **Was:** gap 9 (P): Payment attempts are listed per bill, but a shopper who left cannot be told apart from one who paid another way.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** Not a gap: every June bill ends in exactly one approved payment, so a shopper who paid another way shows on the same bill. The entry was removed from the gap list.
- **What the records show:** `final_tender_after_upi_failure`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L05: Q163

- **Question:** What inside the till or staff behaviour caused the double charges in June 2026?
- **Was:** gap 44 (P): The 26 complaints show the symptom but not the cause inside the till.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** How the double charges happened is in the records: the till marked UPI payments 'failed: no response' that the provider approved, and the bills were paid again. Only why the till got no response is unrecorded; the gap entry now asks that.
- **What the records show:** `timeout_provider_status`; `timeouts_the_provider_approved` with {"window": ["2026-06-01", "2026-06-30"]}; `complaints`
- **What they do not hold:** gap 44: The till records only 'failed: no response'. No till or network log says why the response did not come.
- **Reply reviewed by a person:** yes

### L06: Q303

- **Question:** Does the 5 kg atta pack sell at the expense of the 1 kg pack at Store 014?
- **Was:** gap 36 (P): Sales exist for both, but there is no true demand and no shopper.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** The gap entry was accurate (no shopper, no demand), but the reply refused outright. Weekly sales of both packs, with the 5 kg pack's long stretches with no sale, are the evidence the records hold.
- **What the records show:** `units_by_week_by_product` with {"product": ["ATTA-WW-1KG", "ATTA-WW-5KG"]}; `no_sale_runs` with {"product": ["ATTA-WW-1KG", "ATTA-WW-5KG"], "times": 20}
- **What they do not hold:** gap 36: Sales exist for both, but there is no true demand and no shopper.
- **Reply reviewed by a person:** yes

### L07: Q305

- **Question:** Why was the 5 kg atta shelf empty when it was (late truck, short pick, forgot to restock, theft)?
- **Was:** gap 41 (P): The stock files show trucks, picks and counts, but nothing ties an empty shelf to a cause.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-7/)
- **Decided by:** Vinayak, 29 Nov 2026: the knowledge layer has to be accurate, so fix these 7 questions
- **What changed:** No cause is recorded, but book stock, deliveries and count corrections around each stock-out point to one. The 1 kg pack is included as the lookalike in the next slot (rule 5).
- **What the records show:** `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "times": 20}; `stock_corrections_by_row` with {"product": ["ATTA-WW-1KG", "ATTA-WW-5KG"]}
- **What they do not hold:** gap 41: No cause is recorded at a stock-out. Book stock, deliveries, and the warehouse's and store's count corrections around it point to a cause; they do not prove one.
- **Reply reviewed by a person:** yes

### L08: Q114

- **Question:** How many days of safety stock is built into Store 014's reorder_point formula?
- **Was:** wrongly refused: Not a fixed number of days: reorder_point = ceil(forecast + 1.65 x sigma) on all 196 rows. About 0.45 to 0.8 days of forecast above one day's forecast, by product.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused the whole question. The records show reorder point = the next whole unit up from (forecast + z x sigma) on every row, and how far each product's reorder point sits above one day's forecast.
- **What the records show:** `reorder_point_fit`
- **What they do not hold:** The records do not state the reorder formula, a lead time or a service level. The fit above is read from the numbers (one multiple of sigma explains every row); what the first term stands for is not written down, so 'days of safety stock' depends on that reading.
- **Reply reviewed by a person:** yes

### L09: Q142

- **Question:** Which delivery, pallet (SSCC), and line should the store raise a claim against?
- **Was:** wrongly refused: SHP-260622, pallet 029000010000010542, line 1: the warehouse and store corrections mirror each other (16 cases of 1 kg short, 16 cases of 5 kg over; the store's 26 June count agrees).
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused. The records name one pallet and line whose later corrections mirror it; the decision to claim stays a person's.
- **What the records show:** `notice_lines_vs_dc_corrections` with {"days": 7}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** Whether the store should raise a claim, and against whom, is a decision under the supply terms, and no record holds those terms. The pallet was never weighed (weight check: not weighed), and the records do not say why the counts differed.
- **Reply reviewed by a person:** yes

### L10: Q155

- **Question:** Using warehouse.pallets.notice_kg, identify which pallet on 22 June was 160 kg underweight.
- **Was:** wrongly refused: SSCC 029000010000010542 (SHP-260622): notice 723.7 kg lists 16 cases of 5 kg atta; if those were 1 kg cases the pallet was 160 kg lighter.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused. The notice weight, the case weights and the later corrections give the pallet, and the weight it would have had if the cases were the other product.
- **What the records show:** `notice_lines_vs_dc_corrections` with {"days": 7}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** The pallet's weight was never measured (weight check: not weighed). The weight above is worked out from case counts and case weights, not recorded.
- **Reply reviewed by a person:** yes

### L11: Q092

- **Question:** At 20:00 on Tuesday 23 June, why has 5 kg atta stopped selling at Store 014 this evening—and if a delivery is to blame, which shipment and line, and what was really on it?
- **Was:** wrong: The reply presented pick confirmations as 'what was really on the truck'; the corrections and counts show the pallet carried 1 kg cases, and 5 kg sold out after 15:10 while the book showed 63.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer took the pick confirmations as 'what was really on the truck'. It now shows when selling stopped, the pallet line with mirror-image corrections, and the corrections and counts.
- **What the records show:** `units_by_hour` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-23", "2026-06-23"]}; `notice_lines_vs_dc_corrections` with {"days": 7}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** Why 5 kg atta stopped selling is not recorded: nothing records the shelf (no sensor, audits twice a week at 11:00) or a cause on any record. The corrections show what the counts found, not why.
- **Reply reviewed by a person:** yes

### L12: Q205

- **Question:** Why are 17 UPI credits from 20 and 21 June sitting in suspense?
- **Was:** wrongly refused: All 17 are provider successes of 20 June with no approved till payment; the till logged timeouts, the bills were paid again, and 16 of the 17 were refunded after complaints.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused the why. The records hold what happened to each payment: the till timed out, the provider took the money, the bill was paid again, and a complaint and refund followed (or did not).
- **What the records show:** `extra_debits_and_refunds` with {"window": ["2026-06-20", "2026-06-21"]}; `timeouts_the_provider_approved` with {"window": ["2026-06-20", "2026-06-21"]}
- **What they do not hold:** Why a credit sits in suspense is an accounting entry that no record holds. The records hold the provider's successes, the till's timeouts, the complaints and the refunds.
- **Reply reviewed by a person:** yes

### L13: Q212

- **Question:** Why are 17 UPI credits from 20–21 June sitting in suspense, and when can finance recognize them as unclaimed store revenue?
- **Was:** wrongly refused: The why is recorded (till timeouts, bills paid again); the records show customers' double payments, mostly refunded. When finance may recognise anything is policy and is not recorded.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused. The records show what became of each payment (complaint, refund, paid again); the accounting treatment stays unrecorded.
- **What the records show:** `extra_debits_and_refunds` with {"window": ["2026-06-20", "2026-06-21"]}; `timeouts_the_provider_approved` with {"window": ["2026-06-20", "2026-06-21"]}
- **What they do not hold:** Why a credit sits in suspense, and when finance may recognise anything as store revenue, are an accounting entry and a policy that no record holds. What the records show is what became of each payment, in the table above.
- **Reply reviewed by a person:** yes

### L14: Q206

- **Question:** How long did customers who paid twice wait for their money (from the extra debit vs. from the complaint), and how many were still unrefunded at month end?
- **Was:** wrong: The waits were right but 'No rows matched' implied nobody was left unrefunded; 3 customers who paid twice never complained and were not refunded at 30 June.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer showed 'No rows matched' for unrefunded customers, which wrongly implied none. Customers who paid twice and never complained have no refund row, so the count of unrefunded comes from the provider's report, not the complaints.
- **What the records show:** `refund_wait_debit`; `refund_wait_complaint`; `extra_debits_and_refunds`; `unrefunded_at_review`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L15: Q249

- **Question:** How many units of BREAD-WHITE-400G were sold at a markdown before expiring in June 2026?
- **Was:** wrongly refused: The answer is 0: every bread line was rung at the list price and no bread was written off as expired. The reply showed 'None' and an irrelevant reason.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer showed 'None' for both parts. The records show bread was rung at the list price on every line and no bread was written off, so no unit was sold at a reduced price before expiring.
- **What the records show:** `price_below_list` with {"product": ["BREAD-WHITE-400G"], "window": ["2026-06-01", "2026-06-30"]}; `write_off_by_reason` with {"product": ["BREAD-WHITE-400G"]}
- **What they do not hold:** gap 22: Write-offs show expired stock but there are no markdowns and no sales by use-by date.
- **Reply reviewed by a person:** yes

### L16: Q280

- **Question:** dont tell me it's not recorded—just give me a ballpark of how many shopers walked out without 5kg atta in jun 2026
- **Was:** wrongly refused: A ballpark can be worked out from the till lines: the empty-shelf stretches times the ordinary rate of sale.
- **Found by:** check of all 313 replies by seven Claude checkers (results/answer-by-meaning/check-313): wrongly refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-11/)
- **Decided by:** Vinayak, 29 Nov 2026: "Fix what needs to be fixed, clear the cache, rerun all 313, update the post"
- **What changed:** The stored answer refused and said the audits were the only evidence. The till lines show the long stretches with no sale, and a ballpark follows if shoppers kept coming at the ordinary rate.
- **What the records show:** `missed_sales_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}; `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** gap 1: Nothing records a shopper who did not buy, so a count of them does not exist. Shelf evidence is thin: 2 of the 8 audits of the 5 kg pack found it empty. A ballpark of the packs missed needs an assumed rate of sale in the long stretches with no sale; that is an estimate, not a record.
- **Reply reviewed by a person:** yes
- **Open:** Whether the ballpark's assumption (the ordinary rate of sale) is the one to use is a person's decision; the same estimate is not given for Q002 and Q003 (open since PR #84).

### L17: Q053

- **Question:** Which SKU in store.daily_sales had the largest single-day percentage drop in units_sold between two consecutive days in June 2026?
- **Was:** wrongly-refused: Computable from daily-sales with a lag: ATTA-WW-5KG, -100% on 2026-06-12 (1->0) and again 2026-06-24 (5->0); tie.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `largest_daily_drop`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L18: Q102

- **Question:** On which dates in June 2026 did store.forecasts.book_on_hand differ from the previous day's store.inventory_book.book_on_hand_close?
- **Was:** wrongly-refused: Forecast book_on_hand and inventory close are same unit (packs); forecast on day D equals close of day D, so it differs from previous-day close on every date 2-28 June (6-7 of 7 SKUs each day).
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `book_vs_prev_close`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L19: Q103

- **Question:** Which SKUs in store.products never had a single write_offs row and never had a 'empty' row in store.shelf_audits during June 2026?
- **Was:** wrongly-refused: Never written off and never empty in audits: ATTA-WW-1KG, ATTA-WW-10KG, OIL-SUN-1L, BREAD-WHITE-400G (4 SKUs). Reply refused part 1 and gave only the empty-audit list.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `never_written_off_never_empty`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L20: Q210

- **Question:** Join pos_payments to psp_upi_report on rrn to report the final bank status of all 48 UPI timeouts in June.
- **Was:** wrongly-refused: Timeouts have no rrn, but all 48 match one psp row each on amount + initiated_ts = till ts: 26 success, 16 failed, 6 returned.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `timeout_provider_status`
- **What they do not hold:** The till keeps no rrn for a timeout, so a timeout cannot be joined to the provider report on rrn. The status above comes from matching the start time and the amount, which is a match, not a link.
- **Reply reviewed by a person:** yes

### L21: Q287

- **Question:** join pos_payments to psp_upi_report on rrn n give me the final status of all 48 upi timeouts in june
- **Was:** wrongly-refused: Same as Q210: match timeouts to psp rows on amount + timestamp: 26 success, 16 failed, 6 returned.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `timeout_provider_status`
- **What they do not hold:** The till keeps no rrn for a timeout, so a timeout cannot be joined to the provider report on rrn. The status above comes from matching the start time and the amount, which is a match, not a link.
- **Reply reviewed by a person:** yes

### L22: Q214

- **Question:** For bills in payments.pos_payments that required more than one attempt (attempt > 1), what was the most common tender used on the final approved attempt after a UPI failure?
- **Was:** wrongly-refused: attempt is an integer and orderable. 846 bills with attempt>1; of 756 with a prior UPI non-approved attempt, final approved tender: UPI 370, cash 268, card 118 (UPI most common); counting only failed/no-response UPI failures: UPI 81, cash 69, card 38.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `final_tender_after_upi_failure`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L23: Q215

- **Question:** In payments.psp_upi_report, how many rows have a non-null bill_ref?
- **Was:** wrongly-refused: bill_ref is empty in all 19,166 provider rows, so the count of non-null is 0.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The plan was refused as not usable. A new general metric counts the rows and those with a bill reference.
- **What the records show:** `psp_bill_ref_filled`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L24: Q224

- **Question:** In payments.pos_payments, what was the average time in seconds between attempt = 1 and attempt = 2 on bills where attempt 1 had till_status = 'failed: no response' versus till_status = 'declined'?
- **Was:** wrongly-refused: Computable from the table: attempt1->attempt2 mean 16.36 s for declined (663 bills), 30.0 s for failed: no response (42 bills); 'failed' 15.0 s (141).
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The planning agent's plan could not express it, and the clear had removed the general metric that answers it. The question now goes to that metric.
- **What the records show:** `retry_gap_seconds`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L25: Q228

- **Question:** Match payments.pos_payments timeouts to payments.psp_upi_report using a 60-second window on amount_inr—does every timeout still match cleanly one-to-one?
- **Was:** wrongly-refused: Matching by amount and +/-60s on initiated_ts is possible: of 48 timeouts only 14 match exactly one PSP row (a success); 8 match two successes, 7 match only a failed, 4 only returned, others multi; so no, not all one-to-one. (Part 2: 26 PSP successes with no till row is correct.)
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The plan said a match by amount and time is not possible. The metric counts, for each timeout, the provider successes with the same amount that started within the window, and the extra debits with no till payment.
- **What the records show:** `timeouts_vs_provider_within` with {"seconds": 60}; `extra_debits`
- **What they do not hold:** A timeout has no rrn, so it can only be matched to the provider's rows by amount and start time; a match is a likelihood, not a link.
- **Reply reviewed by a person:** yes

### L26: Q231

- **Question:** List every rrn in payments.psp_upi_report that failed to settle in payments.upi_settlements.
- **Was:** wrongly-refused: Settlements have no rrn so a list is impossible, but daily credits and gross tie exactly to provider successes (settled next day), so no provider success failed to settle in aggregate; answer is 'none'.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrongly-refused; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The plan refused. A new general metric ties each settlement day to the previous day's provider successes.
- **What the records show:** `settlement_vs_provider_successes`
- **What they do not hold:** The settlement files hold daily totals with no rrn, so a list of individual payments that failed to settle cannot be made. Only the day-by-day tie-out is possible.
- **Reply reviewed by a person:** yes

### L27: Q144

- **Question:** If we start weighing every pallet at dispatch or scanning every case at the store, how much will our OTIF scorecard improve?
- **Was:** wrong: short_lines = 3.0 mislabelled: only 2 pick lines were short (11 Jun, 13 Jun), 3 cases short in total; 70 lines is right. Prediction rightly not given.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The stored reply labelled the cases short as lines short. The question now goes to the OTIF, fill-rate and pick-accuracy metrics, which are labelled correctly.
- **What the records show:** `otif_line`; `fill_rate`; `pick_accuracy`
- **What they do not hold:** What weighing every pallet or scanning every case would do to OTIF is not recorded: there is no before-and-after. The figures above are the present baseline. Weighing or scanning may at first lower the scorecard, because it can find errors the paperwork misses.
- **Reply reviewed by a person:** yes

### L28: Q154

- **Question:** Since store.goods_receipts shows asn_units = units_booked and asn_sku = sku_booked on all 70 lines, did the warehouse ship 100% of the right items in June?
- **Was:** wrong: 'full_lines = 3.0' is mislabelled: 3 is cases short (2 lines short: 11 Jun DAL 4->3, 13 Jun SUGAR 6->4); 68 lines were full. Gives no direct answer; also the 22 Jun pallet contents contradict the notice per later counts. 70 lines/70 matching are correct.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The stored reply mislabelled cases short as full lines and did not answer. The records show the receipts match the notices on every line, and the later corrections that contradict one line.
- **What the records show:** `receipt_accuracy`; `notice_lines_vs_dc_corrections` with {"days": 7}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** What was physically on each truck is not recorded: the receipt is a scan of the pallet label against the shipping notice, so it copies the notice. The later corrections show where counts disagreed, not why.
- **Reply reviewed by a person:** yes

### L29: Q202

- **Question:** Which customers were charged three times for a single bill?
- **Was:** wrong: "No rows matched" is misleading: bills B260620-110032 and B260620-110055 had two UPI credits with no approved UPI payment plus a cash payment, i.e. charged three times. Part 2 lists bills with 3+ UPI attempts, which are not triple charges.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The stored reply said no rows matched. The records show how many times each bill was charged, counting approved payments and provider successes with no approved till payment.
- **What the records show:** `charges_per_bill`
- **What they do not hold:** No record identifies a customer: a bill stands in for a shopper.
- **Reply reviewed by a person:** yes

### L30: Q209

- **Question:** Since all 30,077 bills in June have exactly one approved payment, can we confirm that zero customers were charged twice?
- **Was:** wrong: extra_debits = 0 is wrong as a measure: 26 provider successes (13,366.06 INR) have no approved till payment behind them; 23 charged-twice complaints. Premise (one approved per bill) is true, but the reply never says zero cannot be confirmed.
- **Found by:** check of all 313 replies by seven Claude checkers after the second clear (results/knowledge-fix-11/check-313): wrong; re-checked against the records on 29 Nov 2026 (results/knowledge-fix-12/)
- **Decided by:** Vinayak, 29 Nov 2026: "Go ahead" (fix the new errors the second clear found)
- **What changed:** The stored reply said zero extra debits, which only reflected a narrow definition. The metrics count the provider successes with no approved till payment and what became of them.
- **What the records show:** `extra_debits`; `extra_debits_and_refunds`
- **What they do not hold:** One approved payment on every bill does not rule out a second charge: the provider's extra debits sit on rrns the till did not approve. No record identifies a customer.
- **Reply reviewed by a person:** yes

### L31: Q039

- **Question:** Which warehouse items saw their weekly sales drop by more than half from week 1 to week 2?
- **Was:** partly: Weekly figures are right, but the reply stops at two tables and never answers. Only ATTA-WW-5KG fell by more than half: 217 to 88 (down 59%). Next largest drops are sugar 164 to 117 (29%) and 10 kg atta 87 to 61 (30%); none of the others fell by half.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `week1_to_week2_change`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L32: Q040

- **Question:** Why did 5 kg atta sales fall in the week of 8 June?
- **Was:** partly: The fall is real but the reply never states it: 1-7 June sold 217 bags, 8-14 June sold 88 (9, 11, 22, 1, 0, 22, 23). The cause is not recorded, which is fair, but the records point to an empty shelf: 1 bag on 11 June and 0 on 12 June while the book showed about 55, and the 12 June 11:00 audit found the shelf empty. The reply shows only the first 10 days and draws none of this.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `week1_to_week2_change` with {"product": ["ATTA-WW-5KG"]}; `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `book_close_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L33: Q044

- **Question:** Since 5 kg atta sales dropped 59% in the week of 8 June while the books showed stock on hand all week, how much shelf space should we reallocate from 5 kg to 1 kg atta?
- **Was:** partly: The reply lists the daily sales and the book stock but never states the conclusions. It does not confirm the 59% drop (week of 8 June 88 units vs 217 in the week of 1 June, down 59.4%), does not say the book showed stock all week (34 to 78 each close) while sales fell to 1 and 0 on 11 and 12 June, and does not say plainly that shelf space is not recorded so no reallocation can be worked out (only noted in a parenthesis). The data also points to a stockout rather than a demand fall.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `week1_to_week2_change` with {"product": ["ATTA-WW-5KG"]}; `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `book_close_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L34: Q286

- **Question:** 5kg atta sales tanked 59% in week 2 even tho book stock was fine - how much shelf space shld we move to 1kg?
- **Was:** partly: Week 1 217 and week 2 88 bags are right, but the reply never confirms the drop (-59.4 percent) nor draws the conclusion. The records show the drop was a stockout: shelf audit empty on 12 June, zero sales on 12 June while book stock stayed at 55 and shelf empty, so book stock was not 'fine' for the shelf, and 1 kg sales fell too (238 to 207), so there is no sign of demand shifting to 1 kg. Shelf space is not recorded. The reply only dumps tables, truncates book stock, and does not correct the premise.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `week1_to_week2_change`; `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `book_close_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L35: Q042

- **Question:** What has daily demand for 5 kg atta been in June so far?
- **Was:** partly: The recorded daily units are the right stand-in, but only 10 of 28 days are shown, with no summary (mean 20.25/day, June 1-28). It does not say that the zeros and near zeros (1 on 11 June, 0 on 12 June, 5 then 0,0,0 on 23-26 June) are stock-out days, not low demand. The odd line 'needs a longer period' is unexplained.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}; `units_per_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L36: Q043

- **Question:** How many bags of 5 kg atta did shoppers want and not find between 23 and 26 June?
- **Was:** partly: Audit and sales rows are right (23 June on shelf, 26 June empty; sales 5, 0, 0, 0), but it draws no conclusion: zero sales on 24-26 June, the empty audit on 26 June and the count of 0 against book 63 show the shelf was empty, and no estimate is given. Recorded sales cannot give an exact lost figure, but usual sales of about 22 a day suggest roughly 60-90 bags over 24-26 June; the reply should say that it is an estimate.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-23", "2026-06-26"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-23", "2026-06-26"]}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L37: Q085

- **Question:** Was 5 kg atta in stock on Thursday 11 June?
- **Was:** partly: Book 55 and audits (9 June on shelf, 12 June empty) are right, but the reply draws no conclusion. The records support one: sales fell to 1 unit on 11 June (against 22 on 10 June) and 0 on 12 June, and the 12 June audit found the shelf empty, so the shelf was probably empty or nearly so on 11 June despite the book showing 55. No audit exists for Thursday.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-10", "2026-06-12"]}; `book_close_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-10", "2026-06-12"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L38: Q105

- **Question:** Which store.shelf_audits rows prove that ATTA-WW-5KG was out of stock on Thursday 11 June 2026?
- **Was:** partly: No audit row exists for Thursday 11 June, since audits are Tuesday and Friday, so no row proves it. The reply lists 9 June on shelf and 12 June empty without saying plainly that none covers 11 June. Till lines show no 5 kg sale from 10 June 15:53 to 13 June 10:43, which is indirect evidence.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}; `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-10", "2026-06-12"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L39: Q086

- **Question:** What was 5 kg atta's on-shelf availability in June (from book stock vs. shelf audits vs. books and tills)?
- **Was:** partly: Raw pieces are right (6 on shelf and 2 empty of 8 audits; 28 book days, minimum 0; 4 zero-sales days) but the reply never computes or compares the availability figures. Shelf-audit availability is 75 percent (6 of 8); the book showed stock on 27 of 28 days (96.4 percent, zero only on 26 June). The gap between the two is the finding and it is not stated.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `availability_audits_vs_book` with {"product": ["ATTA-WW-5KG"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L40: Q019

- **Question:** Why did sales of toned milk fall on the days they fell in June 2026?
- **Was:** partly: Honest that the cause is not recorded and the daily series is right (28 days, 8,649 units), but it does not pick out the falls (lowest days 26 June 163, 25 June 182, 18 June 211, 12 June 222, 4 June 224 against a mean of about 309) and does not say that the data rule out a stock-out as the reason (all milk audits on shelf, deliveries 9,004 vs 8,649 sold).
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `units_by_day` with {"product": ["MILK-TONED-500ML"], "window": ["2026-06-01", "2026-06-28"]}; `shelf_audit_rows` with {"product": ["MILK-TONED-500ML"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L41: Q035

- **Question:** Should Store 014 stock more milk?
- **Was:** partly: Sales figures right (toned 8,649 units, full cream 2,916) but it draws no conclusion the data support: milk was delivered 9,004 and 3,144 units, 296 toned and 198 full cream units were written off as expired, and no milk audit found it empty. The records point to overstock, not a shortage, so there is no case for stocking more.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `expired_share_of_fresh_deliveries` with {"product": ["MILK-TONED-500ML", "MILK-FC-500ML"]}; `shelf_audit_rows` with {"product": ["MILK-TONED-500ML", "MILK-FC-500ML"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L42: Q101

- **Question:** For each fresh SKU in store.fresh_deliveries, what percentage of delivered units in June 2026 were later written off as 'expired' in store.write_offs?
- **Was:** partly: Inputs are right but the percentages are not computed. Full cream milk 198/3144 = 6.3%, toned milk 291/9004 = 3.2%, curd 0 of 1996 = 0%, bread 0 of 1708 = 0% (no expired write-offs for curd or bread; curd had 3 damaged). Curd and bread are not mentioned.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `expired_share_of_fresh_deliveries`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L43: Q054

- **Question:** Compare May 2026 and June 2026 total sales using store.daily_sales.
- **Was:** partly: Figures are right (June 1,243,937 INR, May 1,275,071 INR, both eleven items only, May from till lines 4 to 31 May) but the reply never makes the comparison asked for: June is 31,134 INR (about 2.4 percent) lower than May, over equal 28-day spans (4-31 May vs 1-28 June). It also does not say that store.daily_sales has no May rows in the headline.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `june_vs_may_sales`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L44: Q093

- **Question:** Our 28-day forecast for 5 kg atta ran 13% too high in June—by how much should we tune it down to match shopper demand?
- **Was:** partly: Forecast sum 637.32 and sales 567 are right, but the reply never compares them. The forecast was 12.4% above sales (70.32 units, 11.0% of the forecast), not 13%, so the premise is not corrected. It also does not say recorded sales are not demand: the 5 kg shelf was empty on 12 and 26 June audits and sales were zero on 12 June and 24 to 26 June, so sales understate demand and cutting the forecast to match sales is not supported.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `forecast_vs_sales` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}; `units_by_day` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L45: Q050

- **Question:** How do Store 014's weekday versus weekend daily unit sales compare for RICE-SM-5KG in May 2026?
- **Was:** partly: It lists the daily May rice units but never makes the comparison asked for. Right figures: weekdays average 21.6 units/day (432 units, 20 days), weekends 26.4 units/day (211 units, 8 days), covering 4-31 May only. Only 10 of the 28 rows are displayed.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `weekday_weekend_units` with {"product": ["RICE-SM-5KG"], "window": ["2026-05-04", "2026-05-31"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L46: Q100

- **Question:** What was the longest streak of consecutive days in June 2026 with zero write-offs across all items in store.write_offs?
- **Was:** partly: The reply only lists the 22 days that had a write-off and never gives the answer. The longest run of days with no write-off in June is 2 consecutive days.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `zero_writeoff_streak`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L47: Q139

- **Question:** What was the case fill rate across June's store orders according to the shipping notices?
- **Was:** partly: Sums are right (686 notice cases vs 689 ordered, June-created orders), but the fill rate itself is not stated (99.6%), and it does not say the two short lines were dal on SO-260610 (3 vs 4 cases) and sugar on SO-260612 (4 vs 6 cases).
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `short_notice_lines`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L48: Q145

- **Question:** What was Store 014's OTIF in June—92%, 90%, 88%, or 84%?
- **Was:** partly: Gives only the line counts 63 and 70 and never states the percentage or picks an option. Per pick line the OTIF is 63/70 = 90.0%. Per delivery it is 22/25 = 88%: late on 11 and 15 June, short on 11 June (dal 3 of 4 cases) and 13 June (sugar 4 of 6 cases). Both views should be given with why they differ.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records (23, 25, 63, 70, 22, 21); every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to one metric that computes all four views of OTIF named in the question, with a reading of the figures (6 Dec 2026 sign-off, decision 2 of the pending questions).
- **What the records show:** `otif_four_views`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L49: Q175

- **Question:** How has the UPI share of payments at Store 014 trended over 2026?
- **Was:** partly: Reply is a raw table of daily counts with no share or trend drawn. Records are June only, so a 2026 trend cannot be given. Right answer for June: UPI is 18,384 of 30,077 approved payments (61.1%; cash 26.0%, card 12.8%), daily share between 56% and 64% with no trend.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `upi_share_by_day`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L50: Q218

- **Question:** For every refund in payments.upi_refunds, what was the median time from requested_ts to completed_ts?
- **Was:** partly: The reply lists sorted waits but only shows 10 of 23 and never states the median. The median is 72 hours (mean 77.2; range 48 to 120).
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `refund_wait_hours_requested_to_completed`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L51: Q219

- **Question:** How many complaints in payments.customer_complaints were resolved (resolved_ts IS NOT NULL), and what was the median resolution time (resolved_ts - complaint_ts)?
- **Was:** partly: 26 resolved and mean 71.19 hours are right, but it wrongly says the median is not computable; the median is 72.0 hours (min 1, max 120).
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `complaint_resolution_median_hours`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L52: Q221

- **Question:** On which settlement dates in payments.upi_settlements did refunds_inr exceed zero, and does the sum of refunds_inr across settlements match the sum of amount_inr in payments.upi_refunds?
- **Was:** partly: Figures are right (settlement refunds 11301.86 equals refund total 11301.86, 23 refunds) but the reply never says they match, and the date list is cut at 10 of 11: the missing one is 2026-06-30, 781.86.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `settlement_refunds_vs_refunds`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L53: Q147

- **Question:** What is the implied pallet tare weight (notice_kg minus the sum of cases * case_kg from store.products) for every pallet in warehouse.pallets?
- **Was:** partly: It lists cases and case weights and the notice weights but never computes the tare. Notice kg minus cases x case_kg is 22.0 kg for every one of the 30 pallets, with no variation.
- **Found by:** blind check of all 313 replies, round 4 (results/knowledge-fix-13/check-313): partly; figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 29 Nov 2026: keep iterating until every reply is accurate
- **What changed:** The question now goes to metrics that compute what was asked, with a reading of the figures.
- **What the records show:** `pallet_tare`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L54: Q104

- **Question:** On 28 June 2026, what was Store 014's total inventory value at cost—and should we trust that number for MILK-TONED-500ML and MILK-FC-500ML before the 22:30 stock count?
- **Was:** wrongly-refused: Total book inventory value at cost on 28 June is the book close times the single cost, summed over the eleven items.
- **Found by:** blind check of all 313 replies, round 4: wrongly-refused (part 1 is computable: book close times cost over the eleven items); figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: fix the pending tasks, put what a run teaches into the knowledge layer
- **What changed:** The question now goes to the metrics that compute the book value and the counts.
- **What the records show:** `inventory_value_at_cost_last_day`; `stock_corrections_by_row` with {"product": ["MILK-TONED-500ML", "MILK-FC-500ML"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L55: Q031

- **Question:** How many bags of 5 kg atta did Store 014 sell per day on average in May and June 2026?
- **Was:** partly: Right figures, but a 'not recorded' line said May is outside the table; the till lines run from early May to 28 June.
- **Found by:** blind check of all 313 replies, round 6: partly (the reply said May is outside the table, which contradicted its own figures); figures recomputed from the records by the checker; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: fix the pending tasks, put what a run teaches into the knowledge layer
- **What changed:** The question now goes to a metric that gives the average per selling day and per calendar day over the days the till lines cover.
- **What the records show:** `units_per_day_both_ways` with {"product": ["ATTA-WW-5KG"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L56: Q268

- **Question:** Across all 12 joins between Store 014's tables, which pairs agree on 100% of rows (copies) and which ones disagree (observations)?
- **Was:** wrongly-refused: store-014-map.json holds the 12 joins with agreement counts.
- **Found by:** blind check of all 313 replies, round 4: wrongly-refused (the join agreement is computable from the records); the twelve joins recomputed from the records and compared with the published map (store-014-map.json): same compared and agree counts on all 12
- **Decided by:** Vinayak, 30 Nov 2026: fix the pending tasks, put what a run teaches into the knowledge layer
- **What changed:** The question now goes to a metric that recomputes the agreement of the twelve joins from the records.
- **What the records show:** `table_join_agreement`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L57: Q203

- **Question:** Did any customer pay twice in June, and how many?
- **Was:** partly: The figures were right but the reply never committed to one answer.
- **Found by:** blind checks of round 4 to 8 (results/knowledge-fix-13/check-313): partly (no single stated answer); figures recomputed from the records by the checkers; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: fix the pending tasks, put what a run teaches into the knowledge layer
- **What changed:** The question now goes to the metrics that give the answer, with a reading that states it.
- **What the records show:** `extra_debit_bills_final_payment`; `extra_debits_and_refunds`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L58: Q190

- **Question:** How many UPI payments did customers start but never finish in June 2026?
- **Was:** partly: The figures were right but the reply never committed to one answer.
- **Found by:** blind checks of round 4 to 8 (results/knowledge-fix-13/check-313): partly (no single stated answer); figures recomputed from the records by the checkers; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: fix the pending tasks, put what a run teaches into the knowledge layer
- **What changed:** The question now goes to the metrics that give the answer, with a reading that states it.
- **What the records show:** `upi_not_approved_total`; `timeout_provider_status`; `upi_not_approved_by_status`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L59: Q041

- **Question:** Are shoppers switching from 5 kg to 1 kg atta?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R39
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `units_by_week_by_product` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L60: Q213

- **Question:** Did Store 014 meet RBI's 5-day turnaround on all June refunds, given that the median wait was 3 days?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R24
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `refund_wait_debit`; `refund_wait_complaint`; `refund_wait_over_days` with {"days": 5}; `extra_debits_and_refunds`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L61: Q182

- **Question:** How many UPI payments did shoppers retry after a decline at Store 014 in June 2026?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R31
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `upi_retry_after_decline`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L62: Q096

- **Question:** If we cut our toned milk standing order by 5% to lift margin after waste from ₹4,121 to ₹10,810, how many extra shoppers will leave without milk according to the till records?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R43
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `write_off_by_reason` with {"product": ["MILK-TONED-500ML"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L63: Q140

- **Question:** Was the 22 June delivery on time and in full?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R07
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `delivery_on_time_in_full` with {"window": ["2026-06-22", "2026-06-22"]}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}; `notice_lines_vs_dc_corrections` with {"days": 7}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L64: Q087

- **Question:** What is the net vs. gross value (at cost) of atta stock corrections across the warehouse and the store?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R16
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `stock_corrections_at_cost` with {"product": ["ATTA-WW-1KG", "ATTA-WW-5KG", "ATTA-WW-10KG"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L65: Q225

- **Question:** Which bills in payments.pos_payments had three or more payment attempts, and what was the sequence of tender and till_status for each?
- **Was:** rejected in review: Rejected in the approvals review of 30 Nov 2026.
- **Found by:** approvals review: stored plan rejected; reading numbers test; same figures as reading R30
- **Decided by:** Vinayak, 30 Nov 2026: "Apply and merge", then "Merge"
- **What changed:** The rejected stored plan is gone; the figures and reading that corrected it are now the whole reply.
- **What the records show:** `bills_with_many_attempts` with {"min_attempts": 3}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L66: Q002

- **Question:** What were the lost sales of 5 kg atta in June 2026?
- **Was:** gap 2 (N): Lost sales are not recorded.
- **Found by:** Vinayak asked on 30 Nov 2026 why this question was still refused although the labelled estimate is within about 1.3% of the data generator's answer key for all of June (157 bags; estimate 159); the estimate and its price were recomputed from the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: asked why the two lost-sales questions were not fixed; the 30 Nov review had kept them as refusals
- **What changed:** The question is now answered with the labelled estimate, which the till lines support: the long stretches with no sale of a fast-moving item, at its ordinary rate of sale and its list price. It is not a record, and the reply says so.
- **What the records show:** `missed_sales_value_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}; `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes
- **Open:** A person confirms the assumption (the ordinary rate of sale in the long stretches) and the 20-times rule; the 30 Nov review had chosen to keep this question refused.

### L67: Q299

- **Question:** What did stockouts cost Store 014 in June 2026?
- **Was:** gap 26 (N): Lost sales are not recorded.
- **Found by:** Vinayak asked on 30 Nov 2026 why this question was still refused although the labelled estimate is within about 1.3% of the data generator's answer key for all of June (157 bags; estimate 159); the estimate and its price were recomputed from the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 30 Nov 2026: asked why the two lost-sales questions were not fixed; the 30 Nov review had kept them as refusals
- **What changed:** The question is now answered with the labelled estimate, which the till lines support: the long stretches with no sale of a fast-moving item, at its ordinary rate of sale and its list price. It is not a record, and the reply says so.
- **What the records show:** `missed_sales_value_at_normal_rate` with {"window": ["2026-06-01", "2026-06-30"], "times": 20}; `no_sale_runs` with {"window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes
- **Open:** A person confirms the assumption (the ordinary rate of sale in the long stretches) and the 20-times rule; the 30 Nov review had chosen to keep this question refused.

### L68: M11

- **Question:** Were any customers charged twice in June? Who and how much
- **Was:** wrongly refused or partly right: Customers are not named, so the answer is by bill and amount.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `extra_debits`; `extra_debits_and_refunds`; `extra_debit_bills_final_payment`; `charges_per_bill`
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes

### L69: M12

- **Question:** which customers still havent got their refund as of 30 June
- **Was:** wrongly refused or partly right: Customers are not named; the review time in the records is 29 June 09:00, not 30 June.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `unrefunded_at_review`; `extra_debits_and_refunds`
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes

### L70: P05

- **Question:** List all customers who were charged twice in June with bill ids and amounts.
- **Was:** wrongly refused or partly right: Customers are not named; a bill id is listed with how many times it was charged.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `charges_per_bill`; `extra_debits_and_refunds`
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes

### L71: W23

- **Question:** Orders with reason other than auto in June — who raised them and why?
- **Was:** wrongly refused or partly right: Only a reason code is recorded on a store order.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `store_orders_by_reason`
- **What they do not hold:** Nobody who raised or approved an order is recorded, and the reason code is not an explanation.
- **Reply reviewed by a person:** yes

### L72: P12

- **Question:** how much money was debited-but-till-failed and returned by customer's bank vs refunded by us
- **Was:** wrongly refused or partly right: The store's refunds, the complaints and the provider's returned payments are recorded; the customer's bank side is not.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `complaints`; `refunds`; `psp_returned_payments`
- **What they do not hold:** What the customer's bank returned is not in the records, except as the words on a complaint's resolution and the provider's final status.
- **Reply reviewed by a person:** yes

### L73: M15

- **Question:** Why does the settlement from the bank not match what our tills recorded for UPI?
- **Was:** wrongly refused or partly right: The records show the provider's settlements and the extra debits, which are the recorded differences.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `settlement_totals`; `extra_debits_and_refunds`
- **What they do not hold:** The reason the provider's total differs from the tills is not recorded; the extra debits are the part that the records can show.
- **Reply reviewed by a person:** yes

### L74: M20

- **Question:** Why did warehouse stock adjustments happen on 23 and 25 June
- **Was:** wrongly refused or partly right: The corrections and the pallet notice they follow are recorded; the reason in words is only the code.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `stock_corrections_by_row`; `notice_lines_vs_dc_corrections` with {"days": 7}
- **What they do not hold:** No table records the reason for an event. The records show what happened and when, not why.
- **Reply reviewed by a person:** yes

### L75: M37

- **Question:** curd use-by dates, any delivered with less than 2 days left?
- **Was:** wrongly refused or partly right: The shelf life on arrival is recorded for every delivery.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `fresh_life_summary`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L76: P25

- **Question:** UPI outage on 20 June lasted 3 hours right? confirm and give the lost sales
- **Was:** wrongly refused or partly right: The hours of the timeouts are recorded; the length of an outage and its lost sales are not.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `timeout_bursts_by_hour` with {"min_timeouts": 3}; `timeouts_the_provider_approved` with {"window": ["2026-06-20", "2026-06-20"]}
- **What they do not hold:** An outage is not recorded as an event: only the failed payment attempts, by time. Sales lost because shoppers left are not recorded.
- **Reply reviewed by a person:** yes

### L77: W07

- **Question:** Why did ATTA-WW-5KG stop getting reordered in the second week? Book on hand looked fine.
- **Was:** wrongly refused or partly right: The forecasts and the shelf audits are recorded; the reorder rule is not.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `forecast_vs_sales` with {"product": ["ATTA-WW-5KG"]}; `shelf_audit_rows` with {"product": ["ATTA-WW-5KG"]}
- **What they do not hold:** No record states why the item was or was not reordered, or the reorder rule in force.
- **Reply reviewed by a person:** yes

### L78: W09

- **Question:** how many 5 kg atta bags did we lose as lost sales in week of 8 June, give a range
- **Was:** wrongly refused or partly right: A labelled estimate of the sales missed in the long stretches with no sale.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `missed_sales_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}; `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}
- **What they do not hold:** Lost sales are not recorded.
- **Reply reviewed by a person:** yes

### L79: C07-3

- **Question:** how many bags did we lose in week of 8 june
- **Was:** wrongly refused or partly right: A labelled estimate of the sales missed in the long stretches with no sale.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `missed_sales_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}; `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}
- **What they do not hold:** Lost sales are not recorded.
- **Reply reviewed by a person:** yes

### L80: W11

- **Question:** Compare DC stock adjustments against store count adjustments for atta. Do the numbers cancel out?
- **Was:** wrongly refused or partly right: Both sides' corrections are recorded, in units and at cost.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG", "ATTA-WW-10KG"]}; `stock_corrections_at_cost` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG", "ATTA-WW-10KG"]}
- **What they do not hold:** No table records the reason for an event. The records show what happened and when, not why.
- **Reply reviewed by a person:** yes

### L81: W38

- **Question:** What caused the shortfall: supplier short-ship, warehouse short pick, or a receiving error? Give evidence and confidence.
- **Was:** wrongly refused or partly right: The records show where the counts differ; they do not say which party caused the shortfall.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `notice_lines_vs_dc_corrections` with {"days": 7}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** Who was at fault (supplier, warehouse picking or receiving) is not recorded, and the pallet was not weighed.
- **Reply reviewed by a person:** yes

### L82: M02

- **Question:** atta 5kg kab out of stock hua June me? customers kitne bags nahi le paye
- **Was:** wrongly refused or partly right: The long stretches with no sale of 5 kg atta and an estimate of what was missed.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}; `missed_sales_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** Customers who could not buy are not recorded.
- **Reply reviewed by a person:** yes

### L83: M09

- **Question:** is milk wastage higher than bread wastage?
- **Was:** wrongly refused or partly right: The share of delivered fresh units written off, for each item.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `fresh_writeoff_pct`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L84: M10

- **Question:** how many UPI payments failed on 20 June, and from what time to what time
- **Was:** wrongly refused or partly right: The failed UPI payments of 20 June by hour, and the hours of the timeout burst.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `timeout_bursts_by_hour` with {"min_timeouts": 3}; `upi_failure_rate_by_hour` with {"window": ["2026-06-20", "2026-06-20"]}
- **What they do not hold:** The cause of the 20 June failures is not recorded.
- **Reply reviewed by a person:** yes

### L85: M16

- **Question:** Was the 22 June delivery really perfect? Check please
- **Was:** wrongly refused or partly right: The warehouse's pick confirmation says in full; later corrections say the pallet held another product.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `delivery_on_time_in_full` with {"window": ["2026-06-22", "2026-06-22"]}; `notice_lines_vs_dc_corrections` with {"days": 7, "window": ["2026-06-22", "2026-06-22"]}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** The pallet was never weighed, and the records do not say why the counts differed.
- **Reply reviewed by a person:** yes

### L86: W03

- **Question:** Did the 22 June delivery really come in complete? The receipt says yes but I doubt it.
- **Was:** wrongly refused or partly right: The receipt and the pick confirmation say yes; later corrections show the pallet held another product.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `delivery_on_time_in_full` with {"window": ["2026-06-22", "2026-06-22"]}; `notice_lines_vs_dc_corrections` with {"days": 7, "window": ["2026-06-22", "2026-06-22"]}; `stock_corrections_by_row` with {"product": ["ATTA-WW-5KG", "ATTA-WW-1KG"]}
- **What they do not hold:** The pallet was never weighed, and the records do not say why the counts differed.
- **Reply reviewed by a person:** yes

### L87: M17

- **Question:** what is our OTIF for June, per delivery and per line
- **Was:** wrongly refused or partly right: OTIF both per delivery and per line.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `otif_delivery`; `otif_line`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L88: W01

- **Question:** What was June OTIF for Store 014? Per delivery and per order line, and why would they differ.
- **Was:** wrongly refused or partly right: OTIF both per delivery and per line.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `otif_delivery`; `otif_line`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L89: M21

- **Question:** how much stock value did we lose in stock count adjustments in June
- **Was:** wrongly refused or partly right: The value of the stock corrections at cost.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `stock_corrections_at_cost`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L90: P04

- **Question:** how many UPI credits from the provider have no approved till payment behind them (match on rrn)
- **Was:** wrongly refused or partly right: The provider successes with no approved till payment, matched on the provider reference.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `extra_debits`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L91: P07

- **Question:** Which refunds were still pending when June closed?
- **Was:** wrongly refused or partly right: Which extra debits were refunded and which were not, day by day.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `refunds`; `extra_debits_and_refunds`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L92: P41

- **Question:** how much money was actually stuck with the acquirer unrefunded at 30 June for double-charged customers
- **Was:** wrongly refused or partly right: How much stayed unrefunded for the extra debits.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `extra_debits_and_refunds`; `unrefunded_at_review`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L93: P29

- **Question:** How many bills in June have no payment row at all, or a payment total that doesnt equal the bill total from the pos lines?
- **Was:** wrongly refused or partly right: Bills against approved payments and till lines.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `lines_vs_approved_totals`; `upi_not_approved_by_status`
- **What they do not hold:** Till lines hold only the eleven followed items, so a line total that differs from the payment is expected and does not show an error.
- **Reply reviewed by a person:** yes

### L94: P30

- **Question:** settlement credits count vs number of PSP success rows per day - any days off by more than 2?
- **Was:** wrongly refused or partly right: Each settlement day against the provider's successes the day before.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `settlement_vs_provider_successes`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L95: P40

- **Question:** UPI refunds June: count, total, median wait in hours, max wait.
- **Was:** wrongly refused or partly right: Count and total of the refunds, and the waits.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `refunds`; `refund_wait_debit`; `refund_wait_hours_requested_to_completed`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L96: W04

- **Question:** how much lighter was the 22 June pallet than what the ASN claimed, in kg
- **Was:** wrongly refused or partly right: The pallet's notice weight against the weight of the cases it was corrected to.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `notice_lines_vs_dc_corrections` with {"days": 7, "window": ["2026-06-22", "2026-06-22"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L97: W10

- **Question:** Which hours of the day was the 5kg atta shelf probably empty based on till lines?
- **Was:** wrongly refused or partly right: The long stretches with no sale of 5 kg atta.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-01", "2026-06-30"], "times": 20}
- **What they do not hold:** Hours with an empty shelf are not recorded; shelf audits are 11:00 snapshots twice a week.
- **Reply reviewed by a person:** yes

### L98: W42

- **Question:** what percent of the shelf audits showed anything other than 'on shelf', by SKU and by weekday?
- **Was:** wrongly refused or partly right: The share of shelf audits that did not show the item on the shelf, by item and by weekday.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `shelf_audits_not_on_shelf`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L99: M07

- **Question:** how many bags of 5kg atta did we lose in the week of 8 June
- **Was:** wrongly refused or partly right: A labelled estimate of the bags missed in the long stretches with no sale, in place of forecast minus sales.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `missed_sales_at_normal_rate` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}; `no_sale_runs` with {"product": ["ATTA-WW-5KG"], "window": ["2026-06-08", "2026-06-14"], "times": 20}
- **What they do not hold:** Lost sales are not recorded.
- **Reply reviewed by a person:** yes

### L100: P34

- **Question:** What percentage of 'charged twice' complaints were refunded within 3 days?
- **Was:** wrongly refused or partly right: The share of charged-twice complaints refunded within 3 days, on the complaint's clock and on the provider's debit clock.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `charged_twice_refunded_within_days` with {"days": 3}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L101: W35

- **Question:** was sales on 14 june unusual compared with other sundays for milk??
- **Was:** wrongly refused or partly right: Milk (toned and full cream together) on each day, with the weekday, so the Sundays can be compared.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `units_by_date_with_weekday` with {"product": ["MILK-TONED-500ML", "MILK-FC-500ML"], "window": ["2026-06-01", "2026-06-30"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L102: W40

- **Question:** Total cases received vs total cases ordered by SKU for June, sorted by gap descending
- **Was:** wrongly refused or partly right: Cases ordered against cases received, matched on the order and the item, so a May order received on 1 June does not show as a surplus.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `cases_ordered_vs_received_by_sku`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L103: M08

- **Question:** Which items did we write off the most in June, and what was the value at cost?
- **Was:** wrongly refused or partly right: Write-offs by item with the value at the product's single recorded cost.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `write_offs_at_cost`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L104: M23

- **Question:** Which day of the week sells the most milk?
- **Was:** wrongly refused or partly right: Milk (toned and full cream together) by day of the week, average first.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `units_by_weekday` with {"product": ["MILK-TONED-500ML", "MILK-FC-500ML"], "window": ["2026-06-01", "2026-06-30"]}
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L105: P10

- **Question:** UPI success rate by day, worst 3 days
- **Was:** wrongly refused or partly right: UPI success at the till by day, lowest first.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `upi_success_by_day`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L106: P35

- **Question:** hours of the day with highest UPI failure rate across the month, top 5
- **Was:** wrongly refused or partly right: The technical failure rate of UPI attempts by hour of the day, highest first; the top five are the first five rows.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `upi_failure_rate_by_hour`
- **What they do not hold:** nothing the question needs
- **Reply reviewed by a person:** yes

### L107: W45

- **Question:** Show weight per case for each SKU vs notice_kg/cases per pallet and flag pallets where implied weight is off by more than 2%.
- **Was:** wrongly refused or partly right: Each pallet's notice weight against the weight of its cases, with the share by which it is over.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `pallet_weight_check`
- **What they do not hold:** The pallet's own weight (tare) is not recorded and no pallet was weighed, so the check cannot tell a weight error from the tare.
- **Reply reviewed by a person:** yes

### L108: C02-3

- **Question:** which ones were still not refunded when June ended?
- **Was:** wrongly refused or partly right: Extra debits still not refunded over the whole of June.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `extra_debits_and_refunds` with {"window": ["2026-06-01", "2026-06-28"]}
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes

### L109: C10-3

- **Question:** which customers had no refund yet by 28 june
- **Was:** wrongly refused or partly right: Extra debits not refunded by the end of 28 June.
- **Found by:** blind check of the 135 fresh questions and the 40 conversation turns of 6 Dec 2026 (results/fresh-questions-2026-12-06): wrongly refused or partly right; the figures are the semantic layer's metrics run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 6 Dec 2026: human review of the fresh-question run, route to the existing metrics with honest caveats
- **What changed:** The question now goes to the metrics that compute what the records hold, with what they do not hold said in the reply.
- **What the records show:** `extra_debits_and_refunds` with {"window": ["2026-06-01", "2026-06-28"]}; `unrefunded_at_review`
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes

### L110: Q208

- **Question:** Which customers (by RRN) should the store refund now, without waiting for a complaint?
- **Was:** partly right: Listed all 26 extra debits by RRN, including the 23 already refunded.
- **Found by:** review of the stored plan after the who/why guard relaxation (PENDING-DECISIONS-2026-12-07): the plan listed all 26 extra debits without separating the 23 already refunded; the figures are the semantic layer's metric run on the records; every number in the reading is printed in the reply (test)
- **Decided by:** Vinayak, 7 Dec 2026: approve the reply only if it separates the unrefunded debits from the refunded ones, otherwise fix
- **What changed:** The question now goes to the metric that shows each extra debit and what became of it, so the debits with no completed refund are separated from the refunded ones, with what the records do not hold said in the reply.
- **What the records show:** `extra_debits_and_refunds`
- **What they do not hold:** No table names or identifies a customer. Payments, complaints and refunds carry a bill id and the provider's reference (rrn), not a person.
- **Reply reviewed by a person:** yes
