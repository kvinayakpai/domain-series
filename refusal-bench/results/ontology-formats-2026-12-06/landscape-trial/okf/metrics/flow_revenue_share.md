---
type: Metric
title: Revenue by flow with share
description: June revenue of the eleven followed items by product flow (DC = warehouse, DSD = direct to store), with each flow's share of the total.
---

# Computation

```sql
select p.flow, round(sum(d.revenue_inr),0) revenue_inr, round(100.0*sum(d.revenue_inr)/(select sum(revenue_inr) from daily_sales),1) share_pct from daily_sales d join products p on p.sku=d.sku group by p.flow order by p.flow
```
