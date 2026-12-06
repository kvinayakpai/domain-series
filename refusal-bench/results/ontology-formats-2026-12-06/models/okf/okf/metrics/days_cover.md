---
type: Metric
title: Days of cover
description: Book stock at the last day divided by the average daily units sold in June.
---

# Computation

```sql
select b.sku, b.book_on_hand_close, round(s.avg_units,1) avg_daily_units, round(b.book_on_hand_close/s.avg_units,1) days from inventory_book b join (select sku, avg(units_sold) avg_units from daily_sales group by sku) s on s.sku=b.sku where b.date=(select max(date) from inventory_book) order by days
```
