---
type: Metric
title: Complaint resolution time
description: 'Hours from a complaint''s complaint_ts to its resolved_ts, for resolved complaints: median and maximum, and how many were resolved.'
---

# Computation

```sql
select (julianday(resolved_ts)-julianday(complaint_ts))*24 from customer_complaints where resolved_ts is not null
```
