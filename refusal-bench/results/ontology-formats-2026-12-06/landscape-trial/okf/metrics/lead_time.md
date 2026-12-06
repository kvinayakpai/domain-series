---
type: Metric
title: Order-to-receipt lead time
description: Hours from the store order being created to the receipt of its line at the back door.
---

# Computation

```sql
select round(avg((julianday(r.received_ts)-julianday(o.created_ts))*24),1) from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku join goods_receipts r on r.shipment_id=n.shipment_id and r.line=n.line
```
