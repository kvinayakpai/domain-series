---
type: Metric
title: Provider rows with a bill reference
description: How many rows the provider's report holds, and how many have a bill reference (bill_ref).
---

# Computation

```sql
select count(*) rows_, count(bill_ref) with_bill_ref, count(*) - count(bill_ref) without_bill_ref from psp_upi_report
```
