-- Store 014 data model (generated). SQLite types; foreign keys are declared but the source data has partial links noted in the comments.

CREATE TABLE "customer_complaints" ( -- one complaint about a debit
  "complaint_ts" TEXT,
  "kind" TEXT,
  "amount_inr" REAL, -- rupees
  "bill_id" TEXT,
  "rrn" TEXT,
  "resolved_ts" TEXT,
  "resolution" TEXT,
  PRIMARY KEY ("rrn")
);

CREATE TABLE "daily_sales" ( -- units and revenue of one product on one day
  "date" TEXT,
  "sku" TEXT,
  "units_sold" REAL, -- units
  "revenue_inr" REAL, -- rupees
  PRIMARY KEY ("date", "sku")
);

CREATE TABLE "pick_confirmations" ( -- one product line confirmed by a picker
  "pick_ts" TEXT,
  "order_id" TEXT,
  "shipment_id" TEXT,
  "line" TEXT,
  "sku" TEXT,
  "slot" TEXT,
  "cases_ordered" REAL, -- cases
  "cases_confirmed" REAL, -- cases
  "confirmed_by" TEXT,
  PRIMARY KEY ("pick_ts")
);

CREATE TABLE "dc_stock_adjustments" ( -- one correction to warehouse (DC) stock
  "adjusted_ts" TEXT,
  "sku" TEXT,
  "slot" TEXT,
  "cases" REAL, -- cases
  "units" REAL, -- units
  "value_at_cost_inr" REAL, -- rupees
  "reason" TEXT,
  PRIMARY KEY ("adjusted_ts")
);

CREATE TABLE "forecasts" ( -- one product's forecast for one day
  "date" TEXT,
  "sku" TEXT,
  "forecast_units_per_day" REAL, -- units
  "sigma" REAL, -- units
  "reorder_point" REAL, -- units
  "order_up_to" REAL, -- units
  "book_on_hand" REAL, -- units
  "on_order" REAL, -- units
  "ordered_units" REAL, -- units
  "method" TEXT,
  PRIMARY KEY ("date", "sku")
);

CREATE TABLE "fresh_deliveries" ( -- one product on one fresh route delivery
  "delivery_ts" TEXT,
  "route" TEXT,
  "sku" TEXT,
  "units" REAL, -- units
  "crates" REAL, -- crates
  "use_by" TEXT,
  PRIMARY KEY ("delivery_ts", "sku")
);

CREATE TABLE "goods_receipts" ( -- one pallet line received at the back door
  "grn_id" TEXT,
  "shipment_id" TEXT,
  "sscc" TEXT,
  "line" TEXT,
  "received_ts" TEXT,
  "asn_sku" TEXT,
  "asn_units" REAL, -- units
  "sku_booked" TEXT,
  "units_booked" REAL, -- units
  "receipt_method" TEXT,
  PRIMARY KEY ("grn_id", "line")
);

CREATE TABLE "inventory_book" ( -- one product's closing book stock for a day
  "date" TEXT,
  "sku" TEXT,
  "book_on_hand_close" REAL, -- packs
  PRIMARY KEY ("date", "sku")
);

CREATE TABLE "pallets" ( -- one pallet with its label
  "sscc" TEXT,
  "shipment_id" TEXT,
  "cases" REAL, -- cases
  "notice_kg" REAL, -- kg
  "weight_check" TEXT,
  PRIMARY KEY ("sscc")
);

CREATE TABLE "pos_lines" ( -- one product line on a bill, for the eleven followed items only (a bill's other items are not in this table)
  "bill_id" TEXT,
  "bill_ts" TEXT,
  "line" TEXT,
  "gtin_scanned" TEXT,
  "sku_scanned" TEXT,
  "qty" REAL, -- units
  "unit_price" REAL, -- rupees
  "line_amount" REAL, -- rupees
  PRIMARY KEY ("bill_id", "line")
);

CREATE TABLE "pos_payments" ( -- one try to pay a bill, by one tender
  "bill_id" TEXT,
  "attempt" TEXT,
  "ts" TEXT,
  "tender" TEXT,
  "amount_inr" REAL, -- rupees
  "till_status" TEXT,
  "rrn" TEXT,
  "note" TEXT, -- EMPTY in every row
  PRIMARY KEY ("bill_id", "attempt")
);

CREATE TABLE "products" ( -- one product sold in the store
  "sku" TEXT,
  "gtin" TEXT,
  "name" TEXT,
  "pack" TEXT,
  "case_units" REAL, -- units
  "case_kg" REAL, -- kg
  "flow" TEXT,
  "dc_slot" TEXT,
  "price_inr" REAL, -- rupees
  "cost_inr" REAL, -- rupees
  PRIMARY KEY ("sku")
);

CREATE TABLE "psp_upi_report" ( -- one UPI transaction as the payment provider saw it
  "rrn" TEXT,
  "initiated_ts" TEXT,
  "amount_inr" REAL, -- rupees
  "status" TEXT,
  "status_ts" TEXT,
  "bill_ref" TEXT, -- EMPTY in every row
  PRIMARY KEY ("rrn")
);

CREATE TABLE "shelf_audits" ( -- one product seen or not seen at an 11:00 audit
  "audit_ts" TEXT,
  "sku" TEXT,
  "status" TEXT,
  PRIMARY KEY ("audit_ts", "sku")
);

CREATE TABLE "shipments" ( -- one truck from the warehouse (DC)
  "shipment_id" TEXT,
  "vehicle" TEXT,
  "dispatched_ts" TEXT,
  "slot_start" TEXT,
  "slot_end" TEXT,
  "arrived_ts" TEXT,
  "pallets" REAL, -- pallets
  PRIMARY KEY ("shipment_id")
);

CREATE TABLE "shipping_notice_lines" ( -- one product line on a shipping notice
  "shipment_id" TEXT,
  "sscc" TEXT,
  "line" TEXT,
  "order_id" TEXT,
  "sku" TEXT,
  "gtin" TEXT,
  "cases" REAL, -- cases
  "units" REAL, -- units
  PRIMARY KEY ("shipment_id", "line")
);

CREATE TABLE "stock_counts" ( -- one product counted by hand
  "count_ts" TEXT,
  "sku" TEXT,
  "book_before" REAL, -- packs
  "counted" REAL, -- packs
  "adjustment" REAL, -- packs
  "trigger" TEXT,
  PRIMARY KEY ("count_ts", "sku")
);

CREATE TABLE "store_orders" ( -- one product on an order to the warehouse (DC)
  "order_id" TEXT,
  "sku" TEXT,
  "units" REAL, -- units
  "cases" REAL, -- cases
  "created_ts" TEXT,
  "reason" TEXT,
  PRIMARY KEY ("order_id", "sku")
);

CREATE TABLE "upi_refunds" ( -- one refund sent back to a customer's bank
  "refund_id" TEXT,
  "rrn" TEXT,
  "bill_id" TEXT,
  "amount_inr" REAL, -- rupees
  "trigger" TEXT,
  "requested_ts" TEXT,
  "completed_ts" TEXT,
  PRIMARY KEY ("refund_id")
);

CREATE TABLE "upi_settlements" ( -- one day's UPI money credited to the store
  "settlement_date" TEXT,
  "upi_credits" REAL, -- credits
  "gross_inr" REAL, -- rupees
  "refunds_inr" REAL, -- rupees
  "mdr_inr" REAL, -- rupees
  "net_inr" REAL, -- rupees
  PRIMARY KEY ("settlement_date")
);

CREATE TABLE "write_offs" ( -- one product written off on one day
  "date" TEXT,
  "sku" TEXT,
  "units" REAL, -- units
  "reason" TEXT,
  PRIMARY KEY ("date", "sku")
);

-- daily_sales(sku) -> products(sku)  [1:many] every row
-- forecasts(sku) -> products(sku)  [1:many] 7 of 11 products forecast
-- fresh_deliveries(sku) -> products(sku)  [1:many] 4 fresh products
-- inventory_book(sku) -> products(sku)  [1:many] 
-- shelf_audits(sku) -> products(sku)  [1:many] 
-- stock_counts(sku) -> products(sku)  [1:many] 
-- store_orders(sku) -> products(sku)  [1:many] 7 products
-- write_offs(sku) -> products(sku)  [1:many] 7 products
-- dc_stock_adjustments(sku) -> products(sku)  [1:many] 
-- pos_lines(sku_scanned) -> products(sku)  [1:many] what the till scanned
-- pos_lines(gtin_scanned) -> products(gtin)  [1:many] barcode scanned
-- shipping_notice_lines(sku) -> products(sku)  [1:many] 
-- shipping_notice_lines(gtin) -> products(gtin)  [1:many] 
-- pick_confirmations(sku) -> products(sku)  [1:many] 
-- goods_receipts(asn_sku) -> products(sku)  [1:many] SKU on the shipping notice
-- goods_receipts(sku_booked) -> products(sku)  [1:many] SKU actually booked at receipt
-- shipping_notice_lines(order_id + sku) -> store_orders(order_id + sku)  [1:1] every order line is shipped as one notice line
-- pick_confirmations(order_id + sku) -> store_orders(order_id + sku)  [1:1] every order line is picked once
-- shipping_notice_lines(shipment_id) -> shipments(shipment_id)  [1:many] 25 shipments, 70 notice lines
-- pallets(shipment_id) -> shipments(shipment_id)  [1:many] 30 pallets
-- pick_confirmations(shipment_id) -> shipments(shipment_id)  [1:many] 
-- goods_receipts(shipment_id) -> shipments(shipment_id)  [1:many] 
-- shipping_notice_lines(sscc) -> pallets(sscc)  [1:many] a pallet carries several lines
-- goods_receipts(sscc) -> pallets(sscc)  [1:many] 
-- goods_receipts(shipment_id + line) -> shipping_notice_lines(shipment_id + line)  [1:1] each notice line is received once
-- pick_confirmations(shipment_id + line) -> shipping_notice_lines(shipment_id + line)  [1:1] each notice line comes from one pick
-- customer_complaints(bill_id) -> pos_payments(bill_id)  [1:many] all 24 complaint bills are in payments
-- upi_refunds(bill_id) -> pos_payments(bill_id)  [1:many] all 21 refund bills are in payments
-- pos_lines(bill_id) -> pos_payments(bill_id)  [1:many] partial: lines hold only the followed items; 13,851 of 27,760 line bills have a payment row (payments are June only)
-- pos_payments(rrn) -> psp_upi_report(rrn)  [1:1] every UPI payment with an rrn is in the bank report; the report has 48 more rrn values the till never recorded
-- customer_complaints(rrn) -> psp_upi_report(rrn)  [1:1] all 26 complaints
-- upi_refunds(rrn) -> psp_upi_report(rrn)  [1:1] all 23 refunds
-- customer_complaints(rrn) -> upi_refunds(rrn)  [1:1] 23 of 26 complaints have a refund; 3 do not