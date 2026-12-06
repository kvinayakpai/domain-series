---
type: Metric
title: Order lines shipped short
description: 'For June store orders: each order line where the shipping notice has fewer cases than ordered (order, item, cases ordered, cases on the notice), then the totals and the case fill rate in percent.'
---

# Computation

```sql
select 0 _order, o.order_id what, o.sku, o.cases ordered_cases, n.cases notice_cases, '' fill_rate_pct from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku where n.cases < o.cases
union all select 1, 'all June orders on the notices', '', sum(o.cases), sum(n.cases), round(100.0*sum(n.cases)/sum(o.cases),2) from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku
order by 1, 2
```
