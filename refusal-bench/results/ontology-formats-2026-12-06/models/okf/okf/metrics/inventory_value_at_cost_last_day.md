---
type: Metric
title: Inventory value at cost on the last day
description: Book stock at the close of the last recorded day times each product's single cost, per product and in total.
---

# Computation

```sql
select 0 _order, i.sku, i.book_on_hand_close, p.cost_inr, round(i.book_on_hand_close*p.cost_inr,2) value_inr from inventory_book i join products p on p.sku=i.sku where i.date=(select max(date) from inventory_book) union all select 1, 'TOTAL', sum(i.book_on_hand_close), null, round(sum(i.book_on_hand_close*p.cost_inr),2) from inventory_book i join products p on p.sku=i.sku where i.date=(select max(date) from inventory_book) order by 1, 2
```
