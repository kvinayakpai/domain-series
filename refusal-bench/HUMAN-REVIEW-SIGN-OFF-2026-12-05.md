# Store 014 — Human Review Sign-Off

**Reviewer / Owner:** Vinayak Pai  
**Review Date:** 2026-12-05  
**Scope:** `refusal-bench/knowledge-layer/` (`learned.json`, `readings.json`, `conversation-rules.json`, `gap-questions-in-benchmark.json`), `refusal-bench/ontology/metrics_def.py`, and `refusal-bench/plan-cache/accepted-plans.json`.

---

## Summary of Actionable Fixes (4 Minor Items)

Before flipping all remaining review flags to `true`, apply these four small edits:

1. **Part B (`accepted-plans.json`):** Prune stale plan `2e1ed1eed3b57a70` (*"Across all 12 joins..."*, `no_record`), which is superseded at runtime by `L56` (`table_join_agreement`).
2. **Part D (`readings.json` — `R42` / `Q074`):** Change *"The count corrections are in units, not packs."* to *"The count corrections are in units, not cases."* (in Store 014, a unit is a pack).
3. **Part D (`readings.json` — `R35` / `Q107`):** Soften *"The count adjustments on atta come from the pallet booked as the wrong size, not from loss."* to *"The count adjustments on atta point to the pallet booked as the wrong size, not to loss."* to match the non-causal phrasing used across all other readings.
4. **Part E (`metrics_def.py` — `delivery_on_time_in_full`):** Change `where {window:s.dispatched_ts}` (and `settings={"window":"s.dispatched_ts"}`) to `s.arrived_ts` so the SQL matches its own description (*"For shipments that arrived in the dates asked"*).

*(Optional: in `learned.json` `L48` / `Q145`, add one sentence noting what the 92% and 84% options represent, or leave as-is to stay strictly within the two computed metrics.)*

---

## Part A. Decisions (3)

| Item | Decision | Notes |
| :--- | :--- | :--- |
| **Lost-sales estimate (`Q002`, `Q280`, `Q299`)** | **Approve** | Confirm the ordinary-rate assumption and the 20× usual-gap rule. For 5 kg atta, the labelled estimate (159 bags / ₹42,135) is within 1.3% of the full-June answer key (157 bags / ₹41,605). `L67` (`Q299`) properly warns that non-atta items rest only on no-sale stretches without an empty shelf audit. |
| **Owner of the store's numbers** | **Set to `Vinayak Pai`** | Confirmed as business owner for derived metrics and knowledge-layer rules. |
| **Period-less questions** | **Keep answering over full coverage** | Continue answering over full recorded coverage (1–28 June, or 4 May–28 June for till lines) while explicitly printing the date window used. |

---

## Part B. Stored Plans Changed After Review (84 of 228)

* **Decision:** **Approve in bulk** via `plan_cache.py review "<question>" "Vinayak"`.
* **Rationale:** Changed plans in `accepted-plans.json` either carry `"accepted_note": "29 Nov 2026: reply differs from the accepted one only by showing more table rows"` or are superseded at runtime by `learned.json` (which the answer path reads before the plan cache).
* **Cleanup:** Remove `2e1ed1eed3b57a70` (superseded by `L56`).

---

## Part C. Learned Entries Not Yet Reviewed (53 of 67)

* **Decision:** **Approve all 53** (`L01`, `L06`–`L07`, `L09`–`L16`, `L18`, `L25`, `L27`–`L29`, `L31`–`L67`).
* **Spot-check highlights:**
  * `L11` (`Q092`) properly flags hindsight vs. 20:00 on 23 June.
  * `L14` (`Q206`) properly separates the 29 June 09:00 review cutoff (`unrefunded_at_review`) from the full records.
  * `L27` (`Q144`) includes the caveat that weighing/scanning may initially lower OTIF.
  * `L66` (`Q002`) and `L67` (`Q299`) clearly label their figures as estimates rather than records.
* **Optional edit:** `L48` (`Q145` — *"What was Store 014's OTIF in June—92%, 90%, 88%, or 84%?"*) explains 90% (`otif_line`) and 88% (`otif_delivery`). Optionally add one sentence noting what 92% (DC report) and 84% (at the shelf / after the 22 June mis-pick) refer to, or keep strictly to the two computed metrics.

---

## Part D. Readings (53)

* **Decision:** **Approve 51 as-is** (including `R02` / `Q090` and `R11` / `Q305` already signed off); **apply 2 minor wording fixes** before setting `reply_reviewed_by_a_person: true`:
  * **`R42` (`Q074`):** Change `"not packs"` → `"not cases"`.
  * **`R35` (`Q107`):** Change `"come from the pallet booked as the wrong size, not from loss"` → `"point to the pallet booked as the wrong size, not to loss"`.

---

## Part E. Proposed Metrics (121 of 139 in `metrics_def.py`)

* **Decision:** **Approve all 121** as owner-confirmed `derived` metrics.
* **Fix:** Align `delivery_on_time_in_full` filter from `s.dispatched_ts` to `s.arrived_ts` to match its description.
* **Portability note (non-blocking for Store 014):** `write_off_rate`, `week1_to_week2_change`, `june_vs_may_sales`, `days_with_no_shipment`, `line_revenue_share_by_tender_by_day`, and `unrefunded_at_review` hardcode June 2026 dates. Parameterize these if `metrics_def.py` is reused on another month.

---

## Part F. Other

* **Gap list (`gap-questions-in-benchmark.json`, 54 items):** **Approve as-is.** All 54 questions are genuinely unanswerable from the 21 tables (footfall, customer ID/LTV/segments, competitor prices, rent/overheads, fridge temperature, batch/lot, cash banking, bank statements, future Diwali sales).
* **Conversation rules (`conversation-rules.json`):** **Confirmed approved** (stamped 30 Nov 2026). All 7 metric labels and 3 rejected shortcuts are accurate. Keep *"no 'high confidence' label allowed"* as the confidence-word rule.
* **LinkedIn slips:** Fix on LinkedIn first, then sync to the site.