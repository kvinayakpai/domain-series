---
type: Metric
title: UPI timeout rate
description: UPI attempts where the till heard nothing back.
---

# Computation

```sql
select sum(till_status='failed: no response') timeouts, round(100.0*avg(till_status='failed: no response'),3) pct from pos_payments where tender='UPI'
```
