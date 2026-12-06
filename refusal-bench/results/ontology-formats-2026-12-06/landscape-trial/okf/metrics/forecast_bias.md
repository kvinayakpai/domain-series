---
type: Metric
title: Forecast bias
description: Net over or under forecast relative to recorded units. Positive = forecast above sales.
---

# Computation

```sql
select round(100.0*sum(f.forecast_units_per_day-s.units_sold)/sum(s.units_sold),1) from forecasts f join daily_sales s on s.date=f.date and s.sku=f.sku
```
