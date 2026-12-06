---
type: Metric
title: Units lost together
description: 'Units lost in June: written off (damaged and expired), lost in count corrections, and both together; the units found in counts are shown apart, since they are not a loss. Theft has no reason code.'
---

# Computation

```sql
select 0 _order, 'written off (damaged and expired)' what, sum(units) units from write_offs union all select 1, 'lost in count corrections', -sum(adjustment) from stock_counts where adjustment<0 union all select 2, 'lost together', (select sum(units) from write_offs)+(select -sum(adjustment) from stock_counts where adjustment<0) union all select 3, 'found in count corrections (not a loss)', sum(adjustment) from stock_counts where adjustment>0 order by 1
```
