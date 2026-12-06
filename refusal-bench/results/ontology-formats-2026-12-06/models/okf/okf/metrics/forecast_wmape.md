---
type: Metric
title: Forecast error (WMAPE vs recorded sales)
description: Total absolute gap between forecast and recorded units, divided by recorded units.
---

# Computation

```sql
select round(100.0*sum(abs(f.forecast_units_per_day-s.units_sold))/sum(s.units_sold),1) from forecasts f join daily_sales s on s.date=f.date and s.sku=f.sku
```
