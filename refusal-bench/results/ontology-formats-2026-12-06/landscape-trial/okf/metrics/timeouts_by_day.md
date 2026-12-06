---
type: Metric
title: UPI timeouts by day
description: 'For each day with a UPI timeout (''failed: no response''): how many, and the share of the day''s UPI attempts; then the total.'
---

# Computation

```sql
select 0 _order, substr(ts,1,10) day, sum(till_status='failed: no response') timeouts, count(*) upi_attempts, round(100.0*sum(till_status='failed: no response')/count(*),2) pct from pos_payments where tender='UPI' group by 2 having timeouts>0
union all select 1, 'all days', sum(till_status='failed: no response'), count(*), round(100.0*sum(till_status='failed: no response')/count(*),2) from pos_payments where tender='UPI' order by 1, 2
```
