# SupplyGraph: a consumer goods maker in Bangladesh: semantic layer

Each metric is defined once, with fixed SQL. Parameters start with a colon; `{col}` is a sensor column. The value is what the SQL gives with the example parameters.

| Metric | Layer | Definition | Example | Value |
|---|---|---|---|---|
| `flow_units` Units by flow | schema | Units in one flow (production, factory_issue, sales_order or delivery_to_distributor), optionally for one product and a date range. | {"flow": "production", "product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"} | 1.65328e+06 |
| `flow_weight` Weight by flow | schema | Weight in one flow, optionally for one product and a date range. | {"flow": "production", "product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"} | 18252.2 |
| `daily_total` Daily total across products | schema | One flow's units summed over all products for each day; its maximum is the largest day. | {"flow": "production"} | table |
| `active_days` Days with any of a flow | schema | Days on which a flow had more than zero units for at least one product. | {"flow": "production"} | 209 |
| `zero_days` Days with none of a flow | schema | Days on which a flow was zero for one product, in a date range. | {"flow": "delivery_to_distributor", "product": "SOS002L09P", "d0": "2023-07-01", "d1": "2023-07-31"} | 1 |
| `products_never_made` Products never produced | schema | Products whose production totals zero over the whole record. | {} | 10 |
| `order_delivery_gap` Orders minus deliveries | ontology | Sales-order units minus delivered units for a product over a date range. | {"product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"} | 24183 |
| `delivered_share` Delivered share of orders | knowledge | Delivered units divided by sales-order units for a product over a date range. | {"product": "SOS001L12P", "d0": "2023-05-01", "d1": "2023-05-31"} | 1.0541 |
| `sites_per_product` Plants and storage locations per product | schema | Distinct plants (or storage locations) where a product is listed. | {"product": "SOS008L02P"} | 10 |
| `products_in_group` Products in a group | schema | Products with a given group code (or subgroup code). | {"g": "S"} | 14 |

## `flow_units`: Units by flow

- **Definition:** Units in one flow (production, factory_issue, sales_order or delivery_to_distributor), optionally for one product and a date range.
- **Formula:** `sum(daily_flows.units) where flow = :flow`
- **SQL:** `select sum(units) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1`
- **Tables:** daily_flows
- **Unit:** units
- **Caveat:** Totals across all plants; no plant split (rule 1). Only 1 January to 9 August 2023 (rule 6).

## `flow_weight`: Weight by flow

- **Definition:** Weight in one flow, optionally for one product and a date range.
- **Formula:** `sum(daily_flows.weight) where flow = :flow`
- **SQL:** `select sum(weight) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1`
- **Tables:** daily_flows
- **Unit:** as in the source
- **Caveat:** The files do not state the weight unit; say so when reporting a weight.

## `daily_total`: Daily total across products

- **Definition:** One flow's units summed over all products for each day; its maximum is the largest day.
- **Formula:** `sum(units) by date`
- **SQL:** `select date, sum(units) from daily_flows where flow = :flow group by date order by 2 desc limit 1`
- **Tables:** daily_flows
- **Unit:** units
- **Caveat:** A day's total, not a line's or a plant's.

## `active_days`: Days with any of a flow

- **Definition:** Days on which a flow had more than zero units for at least one product.
- **Formula:** `count(distinct date where units > 0)`
- **SQL:** `select count(distinct date) from daily_flows where flow = :flow and units > 0`
- **Tables:** daily_flows
- **Unit:** days
- **Caveat:** A zero is a recorded zero: every product has a row for every day and flow.

## `zero_days`: Days with none of a flow

- **Definition:** Days on which a flow was zero for one product, in a date range.
- **Formula:** `count(rows where units = 0)`
- **SQL:** `select count(*) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1 and units = 0`
- **Tables:** daily_flows
- **Unit:** days
- **Caveat:** Zero recorded; the records do not say why.

## `products_never_made`: Products never produced

- **Definition:** Products whose production totals zero over the whole record.
- **Formula:** `count(products where sum(production units) = 0)`
- **SQL:** `select count(*) from (select product from daily_flows where flow = 'production' group by product having sum(units) = 0)`
- **Tables:** daily_flows
- **Unit:** products
- **Caveat:** Not produced in the window; the records say nothing about why.

## `order_delivery_gap`: Orders minus deliveries

- **Definition:** Sales-order units minus delivered units for a product over a date range.
- **Formula:** `sum(sales_order units) - sum(delivery_to_distributor units)`
- **SQL:** `select sum(case when flow = 'sales_order' then units else 0 end) - sum(case when flow = 'delivery_to_distributor' then units else 0 end) from daily_flows where product = :product and date between :d0 and :d1`
- **Tables:** daily_flows
- **Unit:** units
- **Caveat:** A difference of daily totals, not unmet orders: there are no order ids to match an order to its delivery (rule 3).

## `delivered_share`: Delivered share of orders

- **Definition:** Delivered units divided by sales-order units for a product over a date range.
- **Formula:** `sum(delivery units) / sum(sales_order units)`
- **SQL:** `select sum(case when flow = 'delivery_to_distributor' then units end) * 1.0 / sum(case when flow = 'sales_order' then units end) from daily_flows where product = :product and date between :d0 and :d1`
- **Tables:** daily_flows
- **Unit:** share
- **Caveat:** A stand-in only. Not a fill rate or on-time-in-full: no order lines, promised dates or order ids. Label it as one.

## `sites_per_product`: Plants and storage locations per product

- **Definition:** Distinct plants (or storage locations) where a product is listed.
- **Formula:** `count(distinct product_sites.plant)`
- **SQL:** `select count(distinct plant) from product_sites where product = :product`
- **Tables:** product_sites
- **Unit:** plants
- **Caveat:** Listed there, not produced there (rule 2).

## `products_in_group`: Products in a group

- **Definition:** Products with a given group code (or subgroup code).
- **Formula:** `count(distinct products.product where group_code = :g)`
- **SQL:** `select count(distinct product) from products where group_code = :g`
- **Tables:** products
- **Unit:** products
- **Caveat:** Counts distinct codes. POP001L12P is listed twice (rule 9).
