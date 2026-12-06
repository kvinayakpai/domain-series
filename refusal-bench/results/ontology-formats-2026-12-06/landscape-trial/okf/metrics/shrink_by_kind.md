---
type: Metric
title: 'Units lost: written off, and count corrections'
description: Units written off as damaged or expired, and the stock counts' corrections split into losses and gains. Theft is not recorded as a reason.
---

# Computation

```sql
select 0 _order, 'write-off: '||reason kind, sum(units) units from write_offs group by reason union all select 1, 'count correction: losses', sum(adjustment) from stock_counts where adjustment<0 union all select 2, 'count correction: gains', sum(adjustment) from stock_counts where adjustment>0 union all select 3, 'count correction: net', sum(adjustment) from stock_counts order by 1, 2
```
