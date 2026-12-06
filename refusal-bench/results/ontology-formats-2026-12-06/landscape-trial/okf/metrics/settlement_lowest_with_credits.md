---
type: Metric
title: Lowest settlement days
description: The settlement days with the smallest net, split into days with credits and days with only refunds.
---

# Computation

```sql
select settlement_date, cast(upi_credits as int) credits, round(gross_inr,2) gross_inr, round(refunds_inr,2) refunds_inr, round(net_inr,2) net_inr from upi_settlements order by case when upi_credits>0 then 1 else 0 end desc, net_inr limit 3
```
