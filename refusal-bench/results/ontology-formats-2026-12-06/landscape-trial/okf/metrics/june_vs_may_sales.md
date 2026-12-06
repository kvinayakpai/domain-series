---
type: Metric
title: Sales in May and June, same length
description: Rupees sold of the eleven followed items from the till lines over 4 to 31 May and over 1 to 28 June (28 days each), and the difference in rupees and percent.
---

# Computation

```sql
with per as (select (select min(date) from daily_sales) cs, (select max(date) from daily_sales) ce, date((select min(date) from daily_sales),'-28 day') ps, date((select min(date) from daily_sales),'-1 day') pe) select round(sum(case when substr(bill_ts,1,10) between (select ps from per) and (select pe from per) then line_amount end),0) may_4_to_31_inr, round(sum(case when substr(bill_ts,1,10) between (select cs from per) and (select ce from per) then line_amount end),0) june_1_to_28_inr, round(sum(case when substr(bill_ts,1,10) between (select cs from per) and (select ce from per) then line_amount end)-sum(case when substr(bill_ts,1,10) between (select ps from per) and (select pe from per) then line_amount end),0) difference_inr, round(100.0*(sum(case when substr(bill_ts,1,10) between (select cs from per) and (select ce from per) then line_amount end)/sum(case when substr(bill_ts,1,10) between (select ps from per) and (select pe from per) then line_amount end)-1),1) change_pct from pos_lines
```
