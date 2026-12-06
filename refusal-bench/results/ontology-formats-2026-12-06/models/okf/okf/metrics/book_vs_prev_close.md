---
type: Metric
title: Dates the forecast's book stock differs from the previous day's closing book stock
description: 'For each June date after the first: how many product rows have forecasts.book_on_hand different from inventory_book.book_on_hand_close of the day before. Both are in units.'
---

# Computation

```sql
select f.date, count(*) product_rows, sum(f.book_on_hand<>i.book_on_hand_close) differ
from forecasts f join inventory_book i on i.sku=f.sku and i.date=date(f.date,'-1 day')
group by f.date having differ>0 order by f.date
```
