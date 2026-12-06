---
type: Metric
title: Bills with the chosen products together
description: 'Bills that hold at least one pack of every chosen product family (a family is the start of the product code: atta, oil, dal ...), each pair of families, and the bills with any followed product, from the till lines.'
---

# Computation

```sql
with b as (select bill_id, lower(substr(sku_scanned, 1, instr(sku_scanned, '-') - 1)) fam from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1, 2),
named as (select distinct lower(substr(sku, 1, instr(sku, '-') - 1)) fam from products where {product:sku})
select 0 _order, (select group_concat(fam, ' + ' order by fam) from named) || ' (all of them)' items, count(*) bills from (select bill_id from b group by bill_id having count(*) = (select count(*) from named))
union all
select 1, x.fam || ' + ' || y.fam, count(*) from b x join b y on x.bill_id = y.bill_id and x.fam < y.fam group by 2
union all
select 2, 'any followed product', count(distinct bill_id) from pos_lines where {window:bill_ts}
order by 1, 2
```
