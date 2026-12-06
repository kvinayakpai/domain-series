---
type: Metric
title: Notice lines the warehouse later corrected as another product
description: 'A line on a shipping notice is listed when, within the given days after the store booked it, the warehouse corrected another product by the same number of cases the other way, and corrected the notified product by the same number of cases (a mirror pair). For each: the pallet, the line, the notice weight, the corrections, and the weight the pallet would have had if the cases were the other product.'
---

# Computation

```sql
select n.shipment_id, n.sscc, n.line, n.sku notified_as, n.cases, pl.notice_kg pallet_notice_kg, pl.weight_check, g.received_ts received, a.sku other_product, a.adjusted_ts other_corrected, cast(a.cases as int) other_cases, b.adjusted_ts notified_corrected, cast(b.cases as int) notified_cases,
 round(n.cases * (pn.case_kg - po.case_kg), 1) kg_difference, round(pl.notice_kg - n.cases * (pn.case_kg - po.case_kg), 1) pallet_kg_if_other_product
from shipping_notice_lines n
join goods_receipts g on g.sscc = n.sscc and g.line = n.line
join pallets pl on pl.sscc = n.sscc
join products pn on pn.sku = n.sku
join dc_stock_adjustments a on a.sku <> n.sku and a.cases = -n.cases and a.adjusted_ts > g.received_ts and julianday(a.adjusted_ts) - julianday(g.received_ts) <= :days
join products po on po.sku = a.sku
join dc_stock_adjustments b on b.sku = n.sku and b.cases = n.cases and b.adjusted_ts > g.received_ts and julianday(b.adjusted_ts) - julianday(g.received_ts) <= :days
where {product:n.sku} and {window:g.received_ts}
order by g.received_ts, n.sscc, n.line
```
