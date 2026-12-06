---
type: Metric
title: UPI fee at a given rate and cap
description: Approved UPI bills above a given amount, their takings, and what a fee of a given percentage per bill, capped at a given amount, would cost.
---

# Computation

```sql
select count(*) bills, round(sum(amount_inr),2) rupees, round(sum(min(amount_inr*:rate_pct/100.0, :cap)),2) fee, sum(amount_inr*:rate_pct/100.0 > :cap) bills_where_cap_applies from pos_payments where till_status='approved' and tender='UPI' and amount_inr > :above
```
