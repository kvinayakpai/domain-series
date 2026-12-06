---
type: Metric
title: Bills needing a second payment attempt
description: Bills with more than one payment attempt.
---

# Computation

```sql
select count(*) from (select bill_id from pos_payments group by bill_id having count(*)>1)
```
