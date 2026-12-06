---
type: Metric
title: Pick accuracy (lines in full)
description: Share of pick lines where cases confirmed equal cases ordered.
---

# Computation

```sql
select round(100.0*avg(cases_confirmed=cases_ordered),1) pct, count(*) lines from pick_confirmations
```
