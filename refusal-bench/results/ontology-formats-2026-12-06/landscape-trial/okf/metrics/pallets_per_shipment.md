---
type: Metric
title: Pallets per shipment
description: Average pallets on a truck.
---

# Computation

```sql
select round(avg(pallets),2), sum(pallets) from shipments
```
