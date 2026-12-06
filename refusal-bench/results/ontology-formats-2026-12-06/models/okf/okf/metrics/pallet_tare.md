---
type: Metric
title: Implied pallet tare weight
description: Notice weight of each pallet minus the weight of the cases on its notice lines (cases times case_kg).
---

# Computation

```sql
select p.sscc, round(p.notice_kg - sum(n.cases*pr.case_kg),1) tare_kg from pallets p join shipping_notice_lines n on n.sscc=p.sscc join products pr on pr.sku=n.sku group by p.sscc order by p.sscc
```
