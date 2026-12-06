---
type: Metric
title: Book stock at each day's close
description: What the books believed was on hand at the close of each chosen day, for the chosen items.
---

# Computation

```sql
select date, sku, book_on_hand_close from inventory_book where {product:sku} and {window:date} order by sku, date
```
