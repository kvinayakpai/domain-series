---
type: Metric
title: Provider confirmation delay (success rows)
description: 'Seconds from initiated_ts to status_ts on the provider''s success rows: median and maximum.'
---

# Computation

```sql
select (julianday(status_ts)-julianday(initiated_ts))*86400 from psp_upi_report where status='success'
```
