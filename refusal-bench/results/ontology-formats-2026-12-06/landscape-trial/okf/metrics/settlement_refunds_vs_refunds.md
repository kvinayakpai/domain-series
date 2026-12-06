---
type: Metric
title: Refunds in the settlements against the refunds table
description: Each settlement date with refunds above zero and the refunds taken off that day; then the total of those and the total of the completed refunds in the refunds table, with how many there are.
---

# Computation

```sql
select 0 _order, settlement_date what, round(refunds_inr,2) refunds_inr, '' refunds_count from upi_settlements where refunds_inr > 0
union all select 1, 'all settlement dates', round(sum(refunds_inr),2), count(*) from upi_settlements where refunds_inr > 0
union all select 2, 'refunds table (completed)', round(sum(amount_inr),2), count(*) from upi_refunds where completed_ts is not null
order by 1, 2
```
