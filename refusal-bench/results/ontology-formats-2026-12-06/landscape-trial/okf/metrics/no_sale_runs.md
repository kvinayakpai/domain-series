---
type: Metric
title: Runs of trading time with no sale of a product
description: 'For each chosen product: the stretches of trading time (first to last payment of each day) between two sales that are longer than the given multiple of the product''s usual (median) time between sales, with the book stock that day, the units delivered during the stretch and the shelf audits that found it empty; then the total.'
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
long as (select h.sku, h.a, h.b, h.h, u.med from hrs h join usual u on u.sku = h.sku where h.h >= :times * u.med)
select 0 _order, l.sku, l.a run_from, l.b run_to, round(l.h, 1) trading_hours, round(l.h / l.med) times_usual_gap,
 (select book_on_hand_close from inventory_book i where i.sku = l.sku and i.date = substr(l.a, 1, 10)) book_stock_that_day,
 (select coalesce(sum(units_booked), 0) from goods_receipts g where g.sku_booked = l.sku and g.received_ts > l.a and g.received_ts < l.b)
  + (select coalesce(sum(units), 0) from fresh_deliveries f where f.sku = l.sku and f.delivery_ts > l.a and f.delivery_ts < l.b) units_delivered_during,
 (select count(*) from shelf_audits s where s.sku = l.sku and s.audit_ts > l.a and s.audit_ts < l.b and s.status = 'empty') empty_audits_during
from long l
union all
select 1, u.sku, 'total', 'usual gap ' || round(u.med * 60) || ' minutes', round(coalesce((select sum(h) from long where long.sku = u.sku), 0), 1), null, null, null, null from usual u
order by 2, 1, 5 desc
```
