---
type: Metric
title: Units auto-ordered by the forecast
description: Units the system ordered, per the forecast rows.
---

# Computation

```sql
select sum(ordered_units) from forecasts
```
