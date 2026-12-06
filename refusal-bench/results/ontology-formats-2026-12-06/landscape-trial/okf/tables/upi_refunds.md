---
type: Table
title: UPI refund
description: one refund sent back to a customer's bank
---

# Schema

| column | kind |
|---|---|
| refund_id | id |
| rrn | id |
| bill_id | id |
| amount_inr | number |
| trigger | code |
| requested_ts | time |
| completed_ts | time |
