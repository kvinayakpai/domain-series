---
type: Metric
title: Forecast against sales
description: 'For the chosen item over the chosen days: the sum of the forecast''s units per day, the units sold, the difference and the forecast''s excess over sales in percent.'
---

# Computation

```sql
select round(sum(f.forecast_units_per_day),2) forecast_units, sum(s.units_sold) units_sold, round(sum(f.forecast_units_per_day)-sum(s.units_sold),2) difference, round(100.0*(sum(f.forecast_units_per_day)-sum(s.units_sold))/sum(s.units_sold),1) forecast_above_sales_pct, round(100.0*(sum(f.forecast_units_per_day)-sum(s.units_sold))/sum(f.forecast_units_per_day),1) sales_below_forecast_pct from forecasts f join daily_sales s on s.sku=f.sku and s.date=f.date where {product:f.sku} and {window:f.date}
```
