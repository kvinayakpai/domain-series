---
type: Metric
title: Bills with at least a given number of payment attempts, with the sequence
description: 'Each bill with at least the given number of attempts, with its attempts in order: tender and till status.'
---

# Computation

```sql
select bill_id, count(*) attempts, group_concat(tender||':'||till_status, ' > ' order by cast(attempt as int)) sequence from pos_payments group by bill_id having count(*) >= :min_attempts order by attempts desc, bill_id
```
