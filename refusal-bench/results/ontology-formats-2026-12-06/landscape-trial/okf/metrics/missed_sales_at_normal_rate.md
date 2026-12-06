---
type: Metric
title: Sales missed in the long stretches without a sale, at the product's ordinary rate
description: 'For each chosen product: the trading hours in its long stretches without a sale (as in no_sale_runs), the ordinary trading hours, the units sold per ordinary trading hour, and the units and till lines that rate would give in the long stretches. An estimate: it assumes shoppers came at the ordinary rate during the stretches.'
---

# Computation

```sql
with days as (select substr(ts, 1, 10) d, min(ts) o, max(ts) c from pos_payments where {window:ts} group by 1),
sales as (select sku_scanned sku, bill_ts t from pos_lines where {product:sku_scanned} and {window:bill_ts}),
skus as (select distinct sku from sales),
pts as (select sku, t from sales union all select sku, (select min(o) from days) from skus union all select sku, (select max(c) from days) from skus),
seq as (select sku, t a, lead(t) over (partition by sku order by t) b from pts),
runs as (select sku, a, b from seq where b is not null and b > a),
hrs as (select r.sku, r.a, r.b, sum(max(0, (julianday(min(r.b, d.c)) - julianday(max(r.a, d.o))) * 24)) h from runs r join days d on d.o < r.b and d.c > r.a group by r.sku, r.a, r.b),
ranked as (select sku, h, row_number() over (partition by sku order by h) rn, count(*) over (partition by sku) n from hrs),
usual as (select sku, avg(h) med from ranked where rn in ((n + 1) / 2, (n + 2) / 2) group by sku),
long as (select h.sku, h.a, h.b, h.h, u.med from hrs h join usual u on u.sku = h.sku where h.h >= :times * u.med),
run_h as (select sku, sum(h) rh from long group by sku),
all_h as (select sku, sum(h) ah from hrs group by sku),
sold as (select sku_scanned sku, sum(qty) u, count(*) ln from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1)
select s.sku, round(coalesce(r.rh, 0), 1) hours_in_long_stretches, round(a.ah - coalesce(r.rh, 0), 1) ordinary_trading_hours, s.u units_sold, round(s.u / (a.ah - coalesce(r.rh, 0)), 3) units_per_ordinary_hour,
 round(coalesce(r.rh, 0) * s.u / (a.ah - coalesce(r.rh, 0))) estimated_units_missed, round(coalesce(r.rh, 0) * s.ln / (a.ah - coalesce(r.rh, 0))) estimated_till_lines_missed
from sold s join all_h a on a.sku = s.sku left join run_h r on r.sku = s.sku order by s.sku
```
