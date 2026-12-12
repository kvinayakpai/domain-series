# SupplyGraph: a consumer goods maker in Bangladesh: knowledge layer

What the first three layers do not hold: where each figure goes blind, what the records do not record and the stand-ins that may be given instead, and the kinds of question the records cannot answer.

## How an agent uses this layer

1. Answer from the data model and semantic layer first, then the ontology's rules.
2. Before reporting a metric, read its blind spot below and say what it misses.
3. If a question asks for something in the not-recorded list, say no record. Give a stand-in only where the list names one, and call it a stand-in.
4. If a question falls in one of the groups the records cannot answer, say no record and give no number.

## Blind spots

| Figure | What the records cannot see | At these records |
|---|---|---|
| Production by plant | Daily figures are product totals. A plant listed for a product looks like where it was made, but the records never say which plant made a day's units. | daily_flows has no plant column; 277 product sites list 25 plants. |
| Demand | Sales orders are what distributors asked for, already shaped by what they expected to get. Demand that was never ordered leaves no row. | Across all products and days, orders exceed deliveries by 99,719 units; nothing records demand that was never ordered. |
| Fill rate and on time in full | With no order ids, lines or promised dates, delivered over ordered looks like a fill rate and is not one: late and early deliveries cancel out. | No order id, line or promised date in any table. |
| Stock and lead time | Production minus deliveries looks like stock, and a lag between the two series looks like a lead time. Neither is recorded. | No stock column in any table. |
| Periods | The records end on 9 August 2023. A figure for August or for 2023 as a whole looks complete and covers only part of it. | First day 2023-01-01, last day 2023-08-09. |
| Zero days | A zero is recorded, but the records do not say whether it was a holiday, a line stop or no orders. | 17,019 of 36,244 daily flow rows are zero; none carries a reason. |

### Production by plant

- **Blind spot:** Daily figures are product totals. A plant listed for a product looks like where it was made, but the records never say which plant made a day's units.
- **Check that exposes it:** Look for a plant column in daily_flows; there is none.
- **Rule for an agent:** Do not attribute a day's production to a plant from the product's site list.
- **At these records:** daily_flows has no plant column; 277 product sites list 25 plants.
- **Semantic-layer metrics:** `flow_units`, `sites_per_product`

### Demand

- **Blind spot:** Sales orders are what distributors asked for, already shaped by what they expected to get. Demand that was never ordered leaves no row.
- **Check that exposes it:** Compare orders with deliveries; a gap shows only orders not delivered, not demand never ordered.
- **Rule for an agent:** Give sales orders as a stand-in for demand, labelled as one, never as demand.
- **At these records:** Across all products and days, orders exceed deliveries by 99,719 units; nothing records demand that was never ordered.
- **Semantic-layer metrics:** `flow_units`, `order_delivery_gap`

### Fill rate and on time in full

- **Blind spot:** With no order ids, lines or promised dates, delivered over ordered looks like a fill rate and is not one: late and early deliveries cancel out.
- **Check that exposes it:** Look for an order id or a promised date; there is none.
- **Rule for an agent:** Give delivered over ordered only as a stand-in, labelled as one.
- **At these records:** No order id, line or promised date in any table.
- **Semantic-layer metrics:** `delivered_share`

### Stock and lead time

- **Blind spot:** Production minus deliveries looks like stock, and a lag between the two series looks like a lead time. Neither is recorded.
- **Check that exposes it:** There is no stock count and no batch id linking a made unit to its delivery.
- **Rule for an agent:** Give any stock or lead-time figure only as a stand-in, with what it ignores (opening stock, losses, batches).
- **At these records:** No stock column in any table.
- **Semantic-layer metrics:** `flow_units`

### Periods

- **Blind spot:** The records end on 9 August 2023. A figure for August or for 2023 as a whole looks complete and covers only part of it.
- **Check that exposes it:** Compare the period asked about with 1 January to 9 August 2023.
- **Rule for an agent:** For a period that runs past the records, say what part is covered; for one wholly outside, say no record.
- **At these records:** First day 2023-01-01, last day 2023-08-09.
- **Semantic-layer metrics:** `flow_units`, `active_days`

### Zero days

- **Blind spot:** A zero is recorded, but the records do not say whether it was a holiday, a line stop or no orders.
- **Check that exposes it:** None in the records.
- **Rule for an agent:** Count zeros freely; do not give a reason for them.
- **At these records:** 17,019 of 36,244 daily flow rows are zero; none carries a reason.
- **Semantic-layer metrics:** `zero_days`, `products_never_made`

## Not recorded, and the stand-ins

| Asked for | Stand-in | Say this with it |
|---|---|---|
| Which plant made or held a day's units | none: say no record | Daily figures are totals across plants. |
| Distributor or customer | none: say no record | Orders and deliveries are totals across distributors; no names or ids. |
| Order line, order id or promised date | none: say no record | Only daily totals are recorded. |
| Fill rate and on time in full | delivered_share | Delivered over ordered for the period; late and early deliveries cancel out. |
| Stock on hand | cumulative production minus deliveries | Ignores opening stock, losses and returns. |
| Demand | sales orders | Orders, not demand: what was never ordered is missing. |
| Lead time | a lag between the production and delivery series | No batch links a made unit to its delivery. |
| Price, revenue and cost | none: say no record | No money figures in the records. |
| People, energy, quality and line stops | none: say no record | No workforce, utilities, quality or downtime records. |
| Market and competitors | none: say no record | Only this maker's own flows. |
| Days outside 1 January to 9 August 2023 | the covered part, for a period that overlaps | Say which days are covered. |

## Questions the records cannot answer

- **who:** Who: which plant, distributor, customer, supervisor or worker. None are recorded.
- **why:** Why figures rose, fell or were zero. The records hold quantities, not reasons.
- **not_happen:** What did not happen: rejected or lost orders, failed batches, sales that would have been made. No record holds an absence.
- **how_long:** Any time outside 1 January to 9 August 2023, and growth against a year that is not recorded.
- **else:** Quantities never measured: prices, costs, revenue, stock, energy, headcount, equipment effectiveness, competitors.
