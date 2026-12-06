---
type: Metric
title: Fees recorded in the UPI settlements
description: 'The fee (MDR) recorded in the settlements: total, and gross settled, so a fee that is recorded as nothing is visible beside what was settled.'
---

# Computation

```sql
select round(sum(mdr_inr),2) mdr_total_inr, round(sum(gross_inr),2) gross_inr, sum(mdr_inr<>0) days_with_a_fee, count(*) settlement_days from upi_settlements
```
