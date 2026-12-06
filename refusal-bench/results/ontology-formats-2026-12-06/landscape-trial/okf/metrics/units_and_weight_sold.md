---
type: Metric
title: Units and weight sold
description: Packs sold of the chosen products, per product, and the weight they add up to where a pack is sold by weight (kg or g).
---

# Computation

```sql
with w as (select sku, case when pack like '% kg' then cast(substr(pack,1,instr(pack,' ')-1) as real) when pack like '% g' then cast(substr(pack,1,instr(pack,' ')-1) as real)/1000 end kg from products),
r as (select d.sku sku, sum(d.units_sold) units, sum(d.units_sold*w.kg) kg from daily_sales d join w on w.sku=d.sku where {product:d.sku} and {window:d.date} group by d.sku)
select 0 _order, sku, units, round(kg,2) kg from r union all select 1, 'all chosen products', sum(units), round(sum(kg),2) from r order by 1, 2
```
