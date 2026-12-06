---
type: Metric
title: Tender mix
description: Share of takings by way of paying.
---

# Computation

```sql
select tender, round(sum(amount_inr)*100.0/(select sum(amount_inr) from pos_payments where till_status='approved'),1) as pct from pos_payments where till_status='approved' group by tender order by pct desc
```
