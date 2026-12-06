---
type: Metric
title: Settlement identity (net = gross - refunds - MDR)
description: Days on which the settlement arithmetic holds.
---

# Computation

```sql
select sum(abs(gross_inr-refunds_inr-mdr_inr-net_inr)<0.01) ok, count(*) days from upi_settlements
```
