---
type: Metric
title: How often the tables agree where they join
description: 'The twelve joins between Store 014''s tables (pick confirmations, shipping notice, pallet labels, goods receipts, book stock, stock counts, shelf audits, till lines, payments, provider, settlements, refunds): rows compared, rows that agree, and whether the pair agrees on every row (a copy) or only on some (an observation).'
---

# Computation

```sql
with pairs as (select c.count_ts, c.sku, c.adjustment, r.units_booked, row_number() over (partition by c.count_ts, c.sku order by r.received_ts desc) k from stock_counts c join goods_receipts r on r.sku_booked=c.sku and r.received_ts<c.count_ts),
inflow as (select substr(received_ts,1,10) date, sku_booked sku, sum(units_booked) u from goods_receipts group by 1,2 union all select substr(delivery_ts,1,10), sku, sum(units) from fresh_deliveries group by 1,2),
adj as (select substr(count_ts,1,10) date, sku, sum(adjustment) a from stock_counts where substr(count_ts,12,5)<'22:00' group by 1,2 union all select date(substr(count_ts,1,10),'+1 day'), sku, sum(adjustment) from stock_counts where substr(count_ts,12,5)>='22:00' group by 1,2),
d as (select b.date, b.sku, b.book_on_hand_close book, lag(b.book_on_hand_close) over (partition by b.sku order by b.date) prev, coalesce((select sum(u) from inflow i where i.date=b.date and i.sku=b.sku),0) inflow, coalesce((select sum(units_sold) from daily_sales s where s.date=b.date and s.sku=b.sku),0) sold, coalesce((select sum(units) from write_offs w where w.date=b.date and w.sku=b.sku),0) written_off, coalesce((select sum(a) from adj where adj.date=b.date and adj.sku=b.sku),0) counted from inventory_book b),
a as (select audit_ts, sku, status, substr(audit_ts,1,10) date from shelf_audits),
ba as (select a.*, coalesce((select book_on_hand_close from inventory_book k where k.sku=a.sku and k.date=date(a.date,'-1 day')),0) + coalesce((select sum(units_booked) from goods_receipts r where r.sku_booked=a.sku and substr(r.received_ts,1,10)=a.date and r.received_ts<=a.audit_ts),0) + coalesce((select sum(units) from fresh_deliveries f where f.sku=a.sku and substr(f.delivery_ts,1,10)=a.date and f.delivery_ts<=a.audit_ts),0) - coalesce((select sum(qty) from pos_lines l where l.sku_scanned=a.sku and substr(l.bill_ts,1,10)=a.date and l.bill_ts<=a.audit_ts),0) + coalesce((select sum(adjustment) from stock_counts c where c.sku=a.sku and substr(c.count_ts,1,10)=a.date and c.count_ts<=a.audit_ts),0) book_at_audit from a),
sd as (select date(substr(status_ts,1,10),'+1 day') settlement_date, count(*) credits, round(sum(amount_inr),2) gross from psp_upi_report where status='success' group by 1)
select _n _order, pair, how, compared, agree, case when agree=compared then 'agrees on every row (a copy)' else 'disagrees on some rows (an observation)' end kind from (select 1 _n, 'picks and shipping notice' pair, 'item and cases, by shipment and line' how, count(*) compared, sum(p.sku=n.sku and p.cases_confirmed=n.cases) agree from pick_confirmations p join shipping_notice_lines n using (shipment_id, line)
union all select 2, 'shipping notice and pallet labels', 'cases per pallet (SSCC)', count(*), sum(n.cases=p.cases) from (select sscc, sum(cases) cases from shipping_notice_lines group by sscc) n join pallets p using (sscc)
union all select 3, 'shipping notice and goods receipts', 'item and units, by shipment and line', count(*), sum(r.sku_booked=n.sku and r.units_booked=n.units) from goods_receipts r join shipping_notice_lines n on r.shipment_id=n.shipment_id and r.line=n.line
union all select 4, 'goods receipts and stock counts', 'the last receipt before each count survives it', count(*), sum(adjustment > -0.5*units_booked) from pairs where k=1
union all select 5, 'book stock and the day''s movements', 'yesterday''s book plus receipts and deliveries, minus sales and write-offs, plus counts', count(*), sum(book = prev+inflow-sold-written_off+counted) from d where prev is not null
union all select 6, 'book stock and stock counts', 'a count finds no difference from the book', count(*), sum(adjustment=0) from stock_counts
union all select 7, 'book stock and shelf audits', 'an empty shelf when the book is at or below zero', count(*), sum((status='empty')=(book_at_audit<=0)) from ba
union all select 8, 'till lines and payments', 'each June bill on the till lines has one approved payment', count(*), sum(approved=1) from (select l.bill_id, (select count(*) from pos_payments p where p.bill_id=l.bill_id and p.till_status='approved') approved from (select distinct bill_id from pos_lines where substr(bill_ts,1,7)='2026-06') l)
union all select 9, 'approved UPI payments and the provider', 'rrn: provider success for the same amount', count(*), sum(p.status='success' and p.amount_inr=t.amount_inr) from pos_payments t left join psp_upi_report p using (rrn) where t.tender='UPI' and t.till_status='approved'
union all select 10, 'UPI timeouts and the provider', 'start time and amount: the provider also shows a failure', count(*), sum(s.status='failed') from pos_payments p left join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response'
union all select 11, 'provider and settlements', 'each settlement against the previous day''s successes', count(*), sum(coalesce(sd.credits,0)=u.upi_credits and abs(coalesce(sd.gross,0)-u.gross_inr)<0.01) from upi_settlements u left join sd using (settlement_date)
union all select 12, 'provider and refunds', 'rrn: each refund names a success for the same amount', count(*), sum(p.status='success' and p.amount_inr=r.amount_inr) from upi_refunds r left join psp_upi_report p using (rrn)
) order by 1
```
