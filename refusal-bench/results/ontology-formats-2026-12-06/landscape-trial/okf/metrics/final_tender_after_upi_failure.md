---
type: Metric
title: Final approved tender after a UPI failure
description: 'For bills where a UPI attempt did not succeed (declined, failed or no response): the tender of the approved payment that ended the bill, counted by tender. Bills with no approved payment show as none (gave up), with 0 when there are none.'
---

# Computation

```sql
with p as (select distinct bill_id from pos_payments where tender='UPI' and till_status<>'approved'),
e as (select coalesce((select a.tender from pos_payments a where a.bill_id=p.bill_id and a.till_status='approved'),'none (gave up)') final_tender from p)
select final_tender, count(*) bills from e group by 1 union all select 'none (gave up)', 0 where not exists (select 1 from e where final_tender='none (gave up)') order by 2 desc, 1
```
