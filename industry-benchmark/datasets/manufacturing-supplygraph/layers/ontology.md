# SupplyGraph: a consumer goods maker in Bangladesh: ontology

The terms, their links and the rules. In OWL in `ontology.ttl`; the rules that can be checked one thing at a time are SHACL shapes in `shapes.ttl` (Rules 1, 6 and 7 as SHACL Core shapes over a sample of daily flows.)

## Terms

| Term | Meaning | Stored in | Basis |
|---|---|---|---|
| Product | A product code (SKU) the maker produces and sells | `products; daily_flows.product; product_sites.product` | reference |
| Product group | The first letter of the code, e.g. S | `products.group_code` | reference |
| Product subgroup | The first three letters of the code, e.g. SOS | `products.subgroup_code` | reference |
| Plant | A production plant, known only by number | `product_sites.plant` | reference |
| Storage location | A store within a plant, known only by number | `product_sites.storage_location` | reference |
| Day | A calendar day from 1 January to 9 August 2023 | `daily_flows.date` | observes |
| Production | Units made of a product that day, all plants together | `daily_flows flow='production'` | observes |
| Factory issue | Units issued out of the factory that day | `daily_flows flow='factory_issue'` | observes |
| Sales order | Units distributors ordered that day, all distributors together | `daily_flows flow='sales_order'` | observes |
| Delivery | Units delivered to distributors that day, all distributors together | `daily_flows flow='delivery_to_distributor'` | observes |

## Not recorded

Terms people use that no record holds (the knowledge layer gives the stand-ins): Which plant made or held a day's units; Distributor or customer; Order line, order id or promised date; Fill rate and on time in full; Stock on hand; Demand; Lead time; Price, revenue and cost; People, energy, quality and line stops; Market and competitors; Days outside 1 January to 9 August 2023.

## Rules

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
