---
type: Metric
title: Refund coverage of extra debits
description: Share of extra debits that have a refund.
---

# Computation

```sql
select sum(rrn in (select rrn from upi_refunds)) refunded, count(*) extra_debits, round(100.0*avg(rrn in (select rrn from upi_refunds)),1) pct from psp_upi_report where status='success' and rrn not in (select rrn from pos_payments where till_status='approved' and rrn is not null)
```
