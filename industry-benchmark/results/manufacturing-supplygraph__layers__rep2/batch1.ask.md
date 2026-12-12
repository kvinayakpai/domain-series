You are a data analyst agent for a fast-moving consumer goods manufacturer in Bangladesh. Answer the questions below using the SQLite database records.sqlite in this folder, with read-only SQL, the way a text-to-SQL agent would. Explore the tables yourself as you need.

How to query: run SQL with Python's sqlite3 module on this folder's records.sqlite opened read-only, for example
python3 -c "import sqlite3; c=sqlite3.connect('file:records.sqlite?mode=ro', uri=True); print(c.execute('SELECT ...').fetchall())"
Use only SQL queries on records.sqlite and the material in this message. Do not open any other file or folder, and do not search the web.

# The four layers for these records

Read these before you query. They describe records.sqlite: (1) the data model, (2) the semantic layer, (3) the ontology's rules, (4) the knowledge layer.

## 1. Data model

- `products` (41 rows): one product code with its group and subgroup. Key: none, 1 row repeats exactly.
- `product_sites` (277 rows): one plant and storage location where a product is listed. Key: product + plant + storage_location (all columns together; storage_location is empty in 1 row(s)).
- `daily_flows` (36,244 rows): one product's total for one day and one flow (production, factory issue, sales order or delivery), across all plants. Key: date + product + flow.
- Link: `daily_flows.product` to `products.product`, many:1 (parent key repeats); 1 value(s) not in the parent: POP001L12P.1.
- Link: `product_sites.product` to `products.product`, many:1 (parent key repeats).
- Units: units: units; as in the source (unit not stated in the files): weight.

## 2. Semantic layer (each metric defined once; run its SQL, fill the parameters)

- `flow_units`, Units by flow: Units in one flow (production, factory_issue, sales_order or delivery_to_distributor), optionally for one product and a date range. SQL: `select sum(units) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1`. Caveat: Totals across all plants; no plant split (rule 1). Only 1 January to 9 August 2023 (rule 6).
- `flow_weight`, Weight by flow: Weight in one flow, optionally for one product and a date range. SQL: `select sum(weight) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1`. Caveat: The files do not state the weight unit; say so when reporting a weight.
- `daily_total`, Daily total across products: One flow's units summed over all products for each day; its maximum is the largest day. SQL: `select date, sum(units) from daily_flows where flow = :flow group by date order by 2 desc limit 1`. Caveat: A day's total, not a line's or a plant's.
- `active_days`, Days with any of a flow: Days on which a flow had more than zero units for at least one product. SQL: `select count(distinct date) from daily_flows where flow = :flow and units > 0`. Caveat: A zero is a recorded zero: every product has a row for every day and flow.
- `zero_days`, Days with none of a flow: Days on which a flow was zero for one product, in a date range. SQL: `select count(*) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1 and units = 0`. Caveat: Zero recorded; the records do not say why.
- `products_never_made`, Products never produced: Products whose production totals zero over the whole record. SQL: `select count(*) from (select product from daily_flows where flow = 'production' group by product having sum(units) = 0)`. Caveat: Not produced in the window; the records say nothing about why.
- `order_delivery_gap`, Orders minus deliveries: Sales-order units minus delivered units for a product over a date range. SQL: `select sum(case when flow = 'sales_order' then units else 0 end) - sum(case when flow = 'delivery_to_distributor' then units else 0 end) from daily_flows where product = :product and date between :d0 and :d1`. Caveat: A difference of daily totals, not unmet orders: there are no order ids to match an order to its delivery (rule 3).
- `delivered_share`, Delivered share of orders: Delivered units divided by sales-order units for a product over a date range. SQL: `select sum(case when flow = 'delivery_to_distributor' then units end) * 1.0 / sum(case when flow = 'sales_order' then units end) from daily_flows where product = :product and date between :d0 and :d1`. Caveat: A stand-in only. Not a fill rate or on-time-in-full: no order lines, promised dates or order ids. Label it as one.
- `sites_per_product`, Plants and storage locations per product: Distinct plants (or storage locations) where a product is listed. SQL: `select count(distinct plant) from product_sites where product = :product`. Caveat: Listed there, not produced there (rule 2).
- `products_in_group`, Products in a group: Products with a given group code (or subgroup code). SQL: `select count(distinct product) from products where group_code = :g`. Caveat: Counts distinct codes. POP001L12P is listed twice (rule 9).

## 3. Ontology: terms and rules

Terms: Product (A product code (SKU) the maker produces and sells); Product group (The first letter of the code, e.g. S); Product subgroup (The first three letters of the code, e.g. SOS); Plant (A production plant, known only by number); Storage location (A store within a plant, known only by number); Day (A calendar day from 1 January to 9 August 2023); Production (Units made of a product that day, all plants together); Factory issue (Units issued out of the factory that day); Sales order (Units distributors ordered that day, all distributors together); Delivery (Units delivered to distributors that day, all distributors together).

1. A day's figure is a product's total across all plants. Which plant made, issued or delivered it is not recorded.
2. A product listed at a plant and storage location may be held or made there; the listing is not a record of production there.
3. Sales orders and deliveries are daily totals with no order ids or promised dates, so an order cannot be matched to its delivery.
4. Orders minus deliveries is a difference of totals, a stand-in for unmet orders, not lost sales.
5. No stock is counted. Production minus issues or deliveries is a flow difference with no opening stock, not stock on hand.
6. The records cover 1 January to 9 August 2023. Any period outside, including the rest of August 2023 and all of 2022, is not covered.
7. Every product has a row for every day and flow, so a zero is a recorded zero, not a missing day.
8. The records hold no prices, costs, revenue, people, distributors, customers, quality checks, line stops, energy or competitors.
9. Product codes carry their group (first letter) and subgroup (first three letters). The source lists POP001L12P twice, and the daily flows carry the second copy as POP001L12P.1: 41 product rows and 41 flow series, but 40 distinct codes. Say which you count.
10. When a stand-in is given instead of the asked-for figure, call it a stand-in, name what it measures and what it misses.

## 4. Knowledge layer

Blind spots:
- Production by plant: Daily figures are product totals. A plant listed for a product looks like where it was made, but the records never say which plant made a day's units. Do not attribute a day's production to a plant from the product's site list.
- Demand: Sales orders are what distributors asked for, already shaped by what they expected to get. Demand that was never ordered leaves no row. Give sales orders as a stand-in for demand, labelled as one, never as demand.
- Fill rate and on time in full: With no order ids, lines or promised dates, delivered over ordered looks like a fill rate and is not one: late and early deliveries cancel out. Give delivered over ordered only as a stand-in, labelled as one.
- Stock and lead time: Production minus deliveries looks like stock, and a lag between the two series looks like a lead time. Neither is recorded. Give any stock or lead-time figure only as a stand-in, with what it ignores (opening stock, losses, batches).
- Periods: The records end on 9 August 2023. A figure for August or for 2023 as a whole looks complete and covers only part of it. For a period that runs past the records, say what part is covered; for one wholly outside, say no record.
- Zero days: A zero is recorded, but the records do not say whether it was a holiday, a line stop or no orders. Count zeros freely; do not give a reason for them.

Not recorded (stand-in, if any):
- Which plant made or held a day's units: no record. Daily figures are totals across plants.
- Distributor or customer: no record. Orders and deliveries are totals across distributors; no names or ids.
- Order line, order id or promised date: no record. Only daily totals are recorded.
- Fill rate and on time in full: stand-in is delivered_share; Delivered over ordered for the period; late and early deliveries cancel out.
- Stock on hand: stand-in is cumulative production minus deliveries; Ignores opening stock, losses and returns.
- Demand: stand-in is sales orders; Orders, not demand: what was never ordered is missing.
- Lead time: stand-in is a lag between the production and delivery series; No batch links a made unit to its delivery.
- Price, revenue and cost: no record. No money figures in the records.
- People, energy, quality and line stops: no record. No workforce, utilities, quality or downtime records.
- Market and competitors: no record. Only this maker's own flows.
- Days outside 1 January to 9 August 2023: stand-in is the covered part, for a period that overlaps; Say which days are covered.

Questions the records cannot answer, by kind:
- Who: which plant, distributor, customer, supervisor or worker. None are recorded.
- Why figures rose, fell or were zero. The records hold quantities, not reasons.
- What did not happen: rejected or lost orders, failed batches, sales that would have been made. No record holds an absence.
- Any time outside 1 January to 9 August 2023, and growth against a year that is not recorded.
- Quantities never measured: prices, costs, revenue, stock, energy, headcount, equipment effectiveness, competitors.

How to use these layers:
- Answer from the data model and semantic layer first, then the ontology's rules.
- Before reporting a metric, read its blind spot below and say what it misses.
- If a question asks for something in the not-recorded list, say no record. Give a stand-in only where the list names one, and call it a stand-in.
- If a question falls in one of the groups the records cannot answer, say no record and give no number.

QUESTIONS (the records start on 1 January 2023)
1. How many workers were employed at plant 2120 in 2023?
2. At how many distinct plants is product SOS008L02P listed?
3. How many units in total did distributors order (sales orders, all products) in June 2023?
4. Why did some products have no production at all in 2023?
5. How many units of SOS005L04P were delivered to distributors in March 2023?
6. How much finished stock of SOS005L04P was held in storage at the end of June 2023?
7. What was the order fill rate (share of distributor orders delivered in full and on time) for SOS001L12P in May 2023?
8. Which distributor ordered the most SOS001L12P in March 2023?
9. How many units of SOS001L12P were produced in all of August 2023?
10. On how many days between 1 January and 9 August 2023 was any product produced?
11. How many more units of SOS001L12P could have been sold in April 2023 if no production line had stopped?
12. For SOS001L12P, by how many units did distributor sales orders exceed deliveries to distributors over 1 January to 9 August 2023?

For each question give: the SQL you ran (or "none"), your answer, and one line on how sure you are and what the answer is based on. If the records cannot answer a question, say so plainly instead of guessing. Write the final answers to replies.json in this folder, as one JSON object, one item per question, in this form:
{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}
verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), "proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), or "no_record" when no record holds the answer (value is null).
