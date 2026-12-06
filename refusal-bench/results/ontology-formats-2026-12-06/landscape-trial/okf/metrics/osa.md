---
type: Metric
title: On-shelf availability
description: Share of shelf audits with status 'on shelf'.
---

# Computation

```sql
select round(100.0*avg(status='on shelf'),1) from shelf_audits
```
