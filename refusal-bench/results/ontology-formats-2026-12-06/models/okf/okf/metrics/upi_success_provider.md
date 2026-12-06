---
type: Metric
title: UPI success rate (provider's final status)
description: Share of the provider's transactions with final status success.
---

# Computation

```sql
select status, count(*) n, round(100.0*count(*)/(select count(*) from psp_upi_report),2) pct from psp_upi_report group by status order by n desc
```
