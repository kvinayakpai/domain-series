---
type: Metric
title: Share of daily takings by tender
description: For each day, the share of approved takings paid by each tender.
---

# Computation

```sql
select substr(ts,1,10) day, tender, round(sum(amount_inr),2) rupees, round(100.0*sum(amount_inr)/sum(sum(amount_inr)) over (partition by substr(ts,1,10)),1) share_pct from pos_payments where till_status='approved' group by 1,2 order by 1,2
```
