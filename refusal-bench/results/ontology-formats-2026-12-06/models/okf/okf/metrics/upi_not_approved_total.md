---
type: Metric
title: UPI attempts not approved, by kind and rate
description: 'June UPI attempts and how many were not approved: declined, till failed, no response; each as a share of all UPI attempts, and the technical failures with and without the timeouts.'
---

# Computation

```sql
select (select count(*) from pos_payments where tender='UPI') upi_attempts, sum(till_status='declined') declined, sum(till_status='failed') failed, sum(till_status='failed: no response') no_response, sum(till_status='failed')+sum(till_status='failed: no response') failed_incl_no_response, round(100.0*sum(till_status='failed')/count(*),2) failed_pct, round(100.0*(sum(till_status='failed')+sum(till_status='failed: no response'))/count(*),2) failed_incl_no_response_pct, sum(till_status<>'approved') not_approved from pos_payments where tender='UPI'
```
