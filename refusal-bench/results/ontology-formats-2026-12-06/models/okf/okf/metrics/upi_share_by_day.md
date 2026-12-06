---
type: Metric
title: UPI share of approved payments by day
description: 'For each day: UPI approved payments as a share of all approved payments, and the overall share for all the days.'
---

# Computation

```sql
select 0 _order, substr(ts,1,10) day, count(*) approved, sum(tender='UPI') upi, round(100.0*sum(tender='UPI')/count(*),1) upi_share_pct from pos_payments where till_status='approved' group by 2 union all select 1, 'all days', count(*), sum(tender='UPI'), round(100.0*sum(tender='UPI')/count(*),1) from pos_payments where till_status='approved' order by 1, 2
```
