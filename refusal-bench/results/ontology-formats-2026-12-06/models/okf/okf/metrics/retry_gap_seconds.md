---
type: Metric
title: Seconds between a failed first payment attempt and the second
description: 'Average seconds from attempt 1 to attempt 2 on the same bill, split by how attempt 1 ended: ''failed: no response'' or ''declined''.'
---

# Computation

```sql
select a1.till_status, count(*) bills, round(avg((julianday(a2.ts)-julianday(a1.ts))*86400.0),2) avg_seconds
from pos_payments a1 join pos_payments a2 on a2.bill_id=a1.bill_id and a2.attempt=2
where a1.attempt=1 and a1.till_status in ('failed: no response','declined') group by a1.till_status order by a1.till_status
```
