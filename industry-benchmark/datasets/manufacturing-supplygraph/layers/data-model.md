# SupplyGraph: a consumer goods maker in Bangladesh: data model

Tables, columns and counts are read from the records. Keys and links were found by testing the data: which columns never repeat, and whether every value in one table exists in the other.

## Tables

| Table | One row is | Rows | Covers | Key |
|---|---|---|---|---|
| `products` | one product code with its group and subgroup | 41 |  | none (1 repeated row) |
| `product_sites` | one plant and storage location where a product is listed | 277 |  | product + plant + storage_location (all columns together; storage_location is empty in 1 row(s)) |
| `daily_flows` | one product's total for one day and one flow (production, factory issue, sales order or delivery), across all plants | 36,244 | 2023-01-01 to 2023-08-09 | date + product + flow |

## Links

| From | To | Cardinality | Values not found in the parent |
|---|---|---|---|
| `daily_flows.product` | `products.product` | many:1 (parent key repeats) | 1 (POP001L12P.1; 884 rows) |
| `product_sites.product` | `products.product` | many:1 (parent key repeats) | none |

## Columns

### `products`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `product` | code |  | 0 | 40 | AT5X5K | SOS500M24P |  |
| `group_code` | code |  | 0 | 5 | A | S | values: S, P, A, M, E |
| `subgroup_code` | code |  | 0 | 19 | AT | SOS |  |

### `product_sites`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `product` | code |  | 0 | 40 | AT5X5K | SOS500M24P |  |
| `plant` | code |  | 0 | 25 | 1901 | 2122 |  |
| `storage_location` | code |  | 1 | 13 | 130 | 2230 |  |

### `daily_flows`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `date` | date |  | 0 | 221 | 2023-01-01 | 2023-08-09 |  |
| `product` | code |  | 0 | 41 | AT5X5K | SOS500M24P |  |
| `flow` | code |  | 0 | 4 | delivery_to_distributor | sales_order | values: delivery_to_distributor, factory_issue, production, sales_order |
| `units` | number | units | 0 | 5,689 | 0 | 29251 |  |
| `weight` | number | as in the source (unit not stated in the files) | 0 | 9,431 | 0 | 538.218 |  |
