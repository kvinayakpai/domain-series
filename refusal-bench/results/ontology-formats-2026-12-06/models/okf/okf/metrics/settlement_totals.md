---
type: Metric
title: UPI settlement totals
description: Gross credited, refunds, merchant discount (MDR) and net, for the month.
---

# Computation

```sql
select round(sum(gross_inr),2) gross, round(sum(refunds_inr),2) refunds, round(sum(mdr_inr),2) mdr, round(sum(net_inr),2) net, sum(upi_credits) credits from upi_settlements
```
