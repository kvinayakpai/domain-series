---
type: Table
title: goods-receipt line
description: one pallet line received at the back door
---

# Schema

| column | kind |
|---|---|
| grn_id | id |
| shipment_id | id |
| sscc | id |
| line | id |
| received_ts | time |
| asn_sku | id |
| asn_units | number |
| sku_booked | id |
| units_booked | number |
| receipt_method | code |
