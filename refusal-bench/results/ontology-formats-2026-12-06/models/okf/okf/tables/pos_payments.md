---
type: Table
title: payment attempt
description: one try to pay a bill, by one tender
---

# Schema

| column | kind |
|---|---|
| bill_id | id |
| attempt | id |
| ts | time |
| tender | code |
| amount_inr | number |
| till_status | code |
| rrn | id |
| note | text |
