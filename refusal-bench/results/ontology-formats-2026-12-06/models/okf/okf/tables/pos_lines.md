---
type: Table
title: till line
description: one product line on a bill, for the eleven followed items only (a bill's other items are not in this table)
---

# Schema

| column | kind |
|---|---|
| bill_id | id |
| bill_ts | time |
| line | id |
| gtin_scanned | id |
| sku_scanned | id |
| qty | number |
| unit_price | number |
| line_amount | number |
