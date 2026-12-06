---
type: Metric
title: Value of the sales missed in the long stretches without a sale, at list price
description: 'For each chosen product: the units that missed_sales_at_normal_rate estimates for its long stretches without a sale, times the product''s list price. An estimate: it assumes shoppers came at the ordinary rate during the stretches and paid the list price.'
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
sold as (select sku_scanned sku, sum(qty) u, count(*) ln from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1),
res as (select s.sku, round(coalesce(r.rh, 0), 1) hours_in_long_stretches, round(a.ah - coalesce(r.rh, 0), 1) ordinary_trading_hours, s.u units_sold,
 round(coalesce(r.rh, 0) * s.u / (a.ah - coalesce(r.rh, 0))) estimated_units_missed, p.price_inr list_price_inr,
 round(round(coalesce(r.rh, 0) * s.u / (a.ah - coalesce(r.rh, 0))) * p.price_inr) estimated_sales_value_missed_inr
from sold s join all_h a on a.sku = s.sku join products p on p.sku = s.sku left join run_h r on r.sku = s.sku)
select * from (select * from res union all select 'total', round(sum(hours_in_long_stretches), 1), null, sum(units_sold), sum(estimated_units_missed), null, sum(estimated_sales_value_missed_inr) from res) order by (sku = 'total'), sku
```
