---
type: Metric
title: MDR rate
description: Merchant discount as a share of gross UPI credited.
---

# Computation

```sql
select round(100.0*sum(mdr_inr)/sum(gross_inr),3) from upi_settlements
```
