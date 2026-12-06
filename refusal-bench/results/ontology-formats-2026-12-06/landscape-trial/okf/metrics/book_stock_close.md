---
type: Metric
title: Book stock at the last day
description: What the books believed was on hand at the close of the last day, per product.
---

# Computation

```sql
select sku, book_on_hand_close from inventory_book where date=(select max(date) from inventory_book) order by sku
```
