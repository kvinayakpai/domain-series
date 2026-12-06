---
type: Metric
title: Till-line revenue by tender, by day
description: 'For each day: the revenue of the till lines (eleven followed items) on bills whose approved payment was UPI, card or cash, and each tender''s share of the day''s till-line revenue; then the same for the whole month.'
---

# Computation

```sql
with a as (select bill_id, tender from pos_payments where till_status='approved' group by bill_id having count(distinct tender)=1), l as (select substr(l.bill_ts,1,10) day, a.tender, sum(l.line_amount) rev from pos_lines l join a on a.bill_id=l.bill_id where substr(l.bill_ts,1,10) between (select min(date) from daily_sales) and (select max(date) from daily_sales) group by 1,2)
select day, tender, round(rev,2) revenue_inr, round(100.0*rev/sum(rev) over (partition by day),1) share_pct from l union all select 'all June', tender, round(sum(rev),2), round(100.0*sum(rev)/(select sum(rev) from l),1) from l group by tender order by 1,2
```
