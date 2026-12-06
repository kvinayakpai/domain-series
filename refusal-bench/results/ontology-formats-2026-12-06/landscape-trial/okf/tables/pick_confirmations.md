---
type: Table
title: pick confirmation
description: one product line confirmed by a picker
---

# Schema

| column | kind |
|---|---|
| pick_ts | time |
| order_id | id |
| shipment_id | id |
| line | id |
| sku | id |
| slot | id |
| cases_ordered | number |
| cases_confirmed | number |
| confirmed_by | code |
