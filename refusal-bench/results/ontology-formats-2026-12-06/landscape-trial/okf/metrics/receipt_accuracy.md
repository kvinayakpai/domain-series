---
type: Metric
title: Receipt accuracy
description: Share of goods-receipt lines booked as the right item and the units on the notice.
---

# Computation

```sql
select round(100.0*avg(asn_sku=sku_booked and asn_units=units_booked),1) pct, count(*) lines from goods_receipts
```
