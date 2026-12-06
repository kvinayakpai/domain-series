---
type: Metric
title: UPI timeouts in a time window by the provider's final status
description: 'Till UPI timeouts (''failed: no response'') on the chosen dates between two times of day (minutes after midnight), matched to the provider''s row by start time and amount: success (debited, a late credit), returned (debited then returned by the bank), failed (never debited).'
---

# Computation

```sql
select coalesce(s.status,'no provider row') provider_status, count(*) timeouts from pos_payments p left join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response' and {window:p.ts} and (cast(substr(p.ts,12,2) as int)*60+cast(substr(p.ts,15,2) as int)) between :from_minute and :to_minute group by 1 order by 2 desc, 1
```
