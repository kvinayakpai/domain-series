---
type: Metric
title: Refund wait (from the extra debit)
description: Days from the extra debit (provider status_ts) to the refund's completed_ts. The clock starts at the debit, not at the complaint (rule 11).
---

# Computation

```sql
select (julianday(r.completed_ts)-julianday(p.status_ts)) from upi_refunds r join psp_upi_report p on p.rrn=r.rrn where r.completed_ts is not null
```
