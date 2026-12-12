"""Hand-written parts of the four layers for the SupplyGraph records (manufacturing).

Everything a person has to decide lives here: what each table's rows are, the units, what each metric means, the
ontology's terms and rules, and the knowledge layer. Facts that can be read from the data (row counts, keys, links,
nulls, ranges) are derived by build_layers.py and never typed in by hand.

Written from the SupplyGraph paper and repository (arXiv 2401.15299, github.com/CIOL-SUST/SupplyGraph) and from testing
the records, not from the benchmark questions: nothing here copies a question's wording or its answer.
"""

NAME = "SupplyGraph: a consumer goods maker in Bangladesh"
DOMAIN = "manufacturing"
DATE = "2026-12-12"

FLOWS = {
    "production": "units made",
    "factory_issue": "units issued out of the factory",
    "sales_order": "units distributors ordered",
    "delivery_to_distributor": "units delivered to distributors",
}

TABLES = {
    "products": dict(
        label="product", role="reference", grain="one product code with its group and subgroup", date_column=None,
        columns={"product": dict(kind="code"), "group_code": dict(kind="code"), "subgroup_code": dict(kind="code")}),
    "product_sites": dict(
        label="product site", role="reference",
        grain="one plant and storage location where a product is listed", date_column=None,
        columns={"product": dict(kind="code"), "plant": dict(kind="code"), "storage_location": dict(kind="code")}),
    "daily_flows": dict(
        label="daily flow", role="observes",
        grain="one product's total for one day and one flow (production, factory issue, sales order or delivery), across all plants",
        date_column="date",
        columns={"date": dict(kind="date"), "product": dict(kind="code"), "flow": dict(kind="code"),
                 "units": dict(kind="number", unit="units", additive=True),
                 "weight": dict(kind="number", unit="as in the source (unit not stated in the files)", additive=True)}),
}

LINKS = [
    ("daily_flows", ["product"], "products", ["product"]),
    ("product_sites", ["product"], "products", ["product"]),
]
META_LINKS = []
RANGES = {"quantity": dict(cols=["units", "weight"], lo=0, hi=1e9)}

METRICS = [
    dict(id="flow_units", name="Units by flow", area="Flows", layer="schema",
         definition="Units in one flow (production, factory_issue, sales_order or delivery_to_distributor), optionally for one product and a date range.",
         formula="sum(daily_flows.units) where flow = :flow",
         sql="select sum(units) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1",
         example={"flow": "production", "product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"}, unit="units",
         caveats="Totals across all plants; no plant split (rule 1). Only 1 January to 9 August 2023 (rule 6)."),
    dict(id="flow_weight", name="Weight by flow", area="Flows", layer="schema",
         definition="Weight in one flow, optionally for one product and a date range.",
         formula="sum(daily_flows.weight) where flow = :flow",
         sql="select sum(weight) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1",
         example={"flow": "production", "product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"}, unit="as in the source",
         caveats="The files do not state the weight unit; say so when reporting a weight."),
    dict(id="daily_total", name="Daily total across products", area="Flows", layer="schema",
         definition="One flow's units summed over all products for each day; its maximum is the largest day.",
         formula="sum(units) by date", sql="select date, sum(units) from daily_flows where flow = :flow group by date order by 2 desc limit 1",
         example={"flow": "production"}, unit="units", caveats="A day's total, not a line's or a plant's."),
    dict(id="active_days", name="Days with any of a flow", area="Flows", layer="schema",
         definition="Days on which a flow had more than zero units for at least one product.",
         formula="count(distinct date where units > 0)", sql="select count(distinct date) from daily_flows where flow = :flow and units > 0",
         example={"flow": "production"}, unit="days", caveats="A zero is a recorded zero: every product has a row for every day and flow."),
    dict(id="zero_days", name="Days with none of a flow", area="Flows", layer="schema",
         definition="Days on which a flow was zero for one product, in a date range.",
         formula="count(rows where units = 0)",
         sql="select count(*) from daily_flows where flow = :flow and product = :product and date between :d0 and :d1 and units = 0",
         example={"flow": "delivery_to_distributor", "product": "SOS002L09P", "d0": "2023-07-01", "d1": "2023-07-31"}, unit="days",
         caveats="Zero recorded; the records do not say why."),
    dict(id="products_never_made", name="Products never produced", area="Products", layer="schema",
         definition="Products whose production totals zero over the whole record.",
         formula="count(products where sum(production units) = 0)",
         sql="select count(*) from (select product from daily_flows where flow = 'production' group by product having sum(units) = 0)",
         example={}, unit="products", caveats="Not produced in the window; the records say nothing about why."),
    dict(id="order_delivery_gap", name="Orders minus deliveries", area="Fulfilment", layer="ontology",
         definition="Sales-order units minus delivered units for a product over a date range.",
         formula="sum(sales_order units) - sum(delivery_to_distributor units)",
         sql="select sum(case when flow = 'sales_order' then units else 0 end) - sum(case when flow = 'delivery_to_distributor' then units else 0 end) "
             "from daily_flows where product = :product and date between :d0 and :d1",
         example={"product": "SOS001L12P", "d0": "2023-01-01", "d1": "2023-08-09"}, unit="units",
         caveats="A difference of daily totals, not unmet orders: there are no order ids to match an order to its delivery (rule 3)."),
    dict(id="delivered_share", name="Delivered share of orders", area="Fulfilment", layer="knowledge",
         definition="Delivered units divided by sales-order units for a product over a date range.",
         formula="sum(delivery units) / sum(sales_order units)",
         sql="select sum(case when flow = 'delivery_to_distributor' then units end) * 1.0 / sum(case when flow = 'sales_order' then units end) "
             "from daily_flows where product = :product and date between :d0 and :d1",
         example={"product": "SOS001L12P", "d0": "2023-05-01", "d1": "2023-05-31"}, unit="share",
         caveats="A stand-in only. Not a fill rate or on-time-in-full: no order lines, promised dates or order ids. Label it as one."),
    dict(id="sites_per_product", name="Plants and storage locations per product", area="Products", layer="schema",
         definition="Distinct plants (or storage locations) where a product is listed.",
         formula="count(distinct product_sites.plant)", sql="select count(distinct plant) from product_sites where product = :product",
         example={"product": "SOS008L02P"}, unit="plants", caveats="Listed there, not produced there (rule 2)."),
    dict(id="products_in_group", name="Products in a group", area="Products", layer="schema",
         definition="Products with a given group code (or subgroup code).",
         formula="count(distinct products.product where group_code = :g)", sql="select count(distinct product) from products where group_code = :g",
         example={"g": "S"}, unit="products", caveats="Counts distinct codes. POP001L12P is listed twice (rule 9)."),
]

TERMS = [
    dict(term="Product", meaning="A product code (SKU) the maker produces and sells", tables="products; daily_flows.product; product_sites.product", basis="reference"),
    dict(term="Product group", meaning="The first letter of the code, e.g. S", tables="products.group_code", basis="reference"),
    dict(term="Product subgroup", meaning="The first three letters of the code, e.g. SOS", tables="products.subgroup_code", basis="reference"),
    dict(term="Plant", meaning="A production plant, known only by number", tables="product_sites.plant", basis="reference"),
    dict(term="Storage location", meaning="A store within a plant, known only by number", tables="product_sites.storage_location", basis="reference"),
    dict(term="Day", meaning="A calendar day from 1 January to 9 August 2023", tables="daily_flows.date", basis="observes"),
    dict(term="Production", meaning="Units made of a product that day, all plants together", tables="daily_flows flow='production'", basis="observes"),
    dict(term="Factory issue", meaning="Units issued out of the factory that day", tables="daily_flows flow='factory_issue'", basis="observes"),
    dict(term="Sales order", meaning="Units distributors ordered that day, all distributors together", tables="daily_flows flow='sales_order'", basis="observes"),
    dict(term="Delivery", meaning="Units delivered to distributors that day, all distributors together", tables="daily_flows flow='delivery_to_distributor'", basis="observes"),
]
NOT_RECORDED_TERMS = ["Which plant made or held a day's units", "Distributor or customer", "Order line, order id or promised date",
                      "Fill rate and on time in full", "Stock on hand", "Demand", "Lead time", "Price, revenue and cost",
                      "People, energy, quality and line stops", "Market and competitors", "Days outside 1 January to 9 August 2023"]
RULES = [
    "A day's figure is a product's total across all plants. Which plant made, issued or delivered it is not recorded.",
    "A product listed at a plant and storage location may be held or made there; the listing is not a record of production there.",
    "Sales orders and deliveries are daily totals with no order ids or promised dates, so an order cannot be matched to its delivery.",
    "Orders minus deliveries is a difference of totals, a stand-in for unmet orders, not lost sales.",
    "No stock is counted. Production minus issues or deliveries is a flow difference with no opening stock, not stock on hand.",
    "The records cover 1 January to 9 August 2023. Any period outside, including the rest of August 2023 and all of 2022, is not covered.",
    "Every product has a row for every day and flow, so a zero is a recorded zero, not a missing day.",
    "The records hold no prices, costs, revenue, people, distributors, customers, quality checks, line stops, energy or competitors.",
    "Product codes carry their group (first letter) and subgroup (first three letters). The source lists POP001L12P twice, and the daily flows carry the second copy as POP001L12P.1: 41 product rows and 41 flow series, but 40 distinct codes. Say which you count.",
    "When a stand-in is given instead of the asked-for figure, call it a stand-in, name what it measures and what it misses.",
]

BLIND_SPOTS = [
    dict(id="no_plant", what="Production by plant",
         blind="Daily figures are product totals. A plant listed for a product looks like where it was made, but the records never say which plant made a day's units.",
         check="Look for a plant column in daily_flows; there is none.",
         agent="Do not attribute a day's production to a plant from the product's site list.",
         metrics=["flow_units", "sites_per_product"]),
    dict(id="orders_not_demand", what="Demand",
         blind="Sales orders are what distributors asked for, already shaped by what they expected to get. Demand that was never ordered leaves no row.",
         check="Compare orders with deliveries; a gap shows only orders not delivered, not demand never ordered.",
         agent="Give sales orders as a stand-in for demand, labelled as one, never as demand.",
         metrics=["flow_units", "order_delivery_gap"]),
    dict(id="no_order_lines", what="Fill rate and on time in full",
         blind="With no order ids, lines or promised dates, delivered over ordered looks like a fill rate and is not one: late and early deliveries cancel out.",
         check="Look for an order id or a promised date; there is none.",
         agent="Give delivered over ordered only as a stand-in, labelled as one.",
         metrics=["delivered_share"]),
    dict(id="no_stock", what="Stock and lead time",
         blind="Production minus deliveries looks like stock, and a lag between the two series looks like a lead time. Neither is recorded.",
         check="There is no stock count and no batch id linking a made unit to its delivery.",
         agent="Give any stock or lead-time figure only as a stand-in, with what it ignores (opening stock, losses, batches).",
         metrics=["flow_units"]),
    dict(id="window", what="Periods",
         blind="The records end on 9 August 2023. A figure for August or for 2023 as a whole looks complete and covers only part of it.",
         check="Compare the period asked about with 1 January to 9 August 2023.",
         agent="For a period that runs past the records, say what part is covered; for one wholly outside, say no record.",
         metrics=["flow_units", "active_days"]),
    dict(id="zeros", what="Zero days",
         blind="A zero is recorded, but the records do not say whether it was a holiday, a line stop or no orders.",
         check="None in the records.",
         agent="Count zeros freely; do not give a reason for them.",
         metrics=["zero_days", "products_never_made"]),
]
REGISTRY = [
    ("Which plant made or held a day's units", None, "Daily figures are totals across plants."),
    ("Distributor or customer", None, "Orders and deliveries are totals across distributors; no names or ids."),
    ("Order line, order id or promised date", None, "Only daily totals are recorded."),
    ("Fill rate and on time in full", "delivered_share", "Delivered over ordered for the period; late and early deliveries cancel out."),
    ("Stock on hand", "cumulative production minus deliveries", "Ignores opening stock, losses and returns."),
    ("Demand", "sales orders", "Orders, not demand: what was never ordered is missing."),
    ("Lead time", "a lag between the production and delivery series", "No batch links a made unit to its delivery."),
    ("Price, revenue and cost", None, "No money figures in the records."),
    ("People, energy, quality and line stops", None, "No workforce, utilities, quality or downtime records."),
    ("Market and competitors", None, "Only this maker's own flows."),
    ("Days outside 1 January to 9 August 2023", "the covered part, for a period that overlaps", "Say which days are covered."),
]
GAP_GROUPS = [
    dict(kind="who", text="Who: which plant, distributor, customer, supervisor or worker. None are recorded."),
    dict(kind="why", text="Why figures rose, fell or were zero. The records hold quantities, not reasons."),
    dict(kind="not_happen", text="What did not happen: rejected or lost orders, failed batches, sales that would have been made. No record holds an absence."),
    dict(kind="how_long", text="Any time outside 1 January to 9 August 2023, and growth against a year that is not recorded."),
    dict(kind="else", text="Quantities never measured: prices, costs, revenue, stock, energy, headcount, equipment effectiveness, competitors."),
]

SHAPES_NOTE = "Rules 1, 6 and 7 as SHACL Core shapes over a sample of daily flows."
