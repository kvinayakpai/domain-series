"""The second half of the Store 014 benchmark, as far as these real datasets allow: does one record agree with another
record of the same thing? No model is involved; these are plain SQL checks, and their output goes to
results/cross-checks.md.

    python3 -I harness/cross_checks.py <manufacturing .sqlite> <energy .sqlite> <out .md>

Manufacturing (SupplyGraph): production, factory issue and delivery are three separate records of the same goods
moving. Without opening stock, a product cannot be delivered before it has been produced, so a day where cumulative
deliveries run ahead of cumulative production means either stock held before 1 January 2023 or records that disagree.
The records cannot tell which.

Energy (3W): each instance is filed under one event by the experts, and each observation inside it also carries a
label. We count how much of each filed instance is labelled as that event, and how many 10-minute pressure means are
zero or below, which for a downhole pressure looks like a dead gauge rather than a real reading.
"""
from __future__ import annotations

import sqlite3
import sys

m = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
e = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
out = ["# Cross-checks between records", "", "## Manufacturing: deliveries against production", ""]

rows = m.execute("""
with c as (
  select product, date,
         sum(case when flow='production' then units else 0 end) over w as cum_prod,
         sum(case when flow='factory_issue' then units else 0 end) over w as cum_issue,
         sum(case when flow='delivery_to_distributor' then units else 0 end) over w as cum_deliv
  from daily_flows
  window w as (partition by product order by date rows between unbounded preceding and current row)
), d as (select product, date, max(cum_prod) p, max(cum_issue) i, max(cum_deliv) dl from c group by product, date)
select product,
       sum(dl > p + 0.5) days_deliv_ahead_of_prod,
       sum(i > p + 0.5) days_issue_ahead_of_prod,
       round(max(dl - p)) worst_gap_units
from d group by product having days_deliv_ahead_of_prod > 0 or days_issue_ahead_of_prod > 0 order by days_deliv_ahead_of_prod desc
""").fetchall()
tot = m.execute("select count(distinct product) from daily_flows").fetchone()[0]
out.append(f"{len(rows)} of {tot} products have at least one day where cumulative deliveries or factory issues run ahead of cumulative production.")
out += ["", "| product | days deliveries ahead of production | days issues ahead of production | largest gap (units) |", "|---|---|---|---|"]
out += [f"| {p} | {a} | {b} | {g:,.0f} |" for p, a, b, g in rows]
out += ["", "POP001L12P.1 is how the source files name a second column headed POP001L12P; the records do not say whether it is a second product."]
t = dict(m.execute("select flow, round(sum(units)) from daily_flows group by flow").fetchall())
out += ["", "Totals, 1 January to 9 August 2023 (units): " + ", ".join(f"{k} {v:,.0f}" for k, v in sorted(t.items())), ""]

out += ["## Energy: event labels against the filed event", "",
        "| filed as | instances | share of observations labelled as that event (steady or transient) | share labelled normal | share with no label |",
        "|---|---|---|---|---|"]
for cls, name, n, ev, nor, nol, tot in e.execute("""
select i.event_class, t.name, count(*), sum(obs_steady_event + obs_transient), sum(obs_normal), sum(obs_no_label), sum(n_obs)
from instances i join event_types t on t.class = i.event_class group by 1, 2 order by 1"""):
    share = "-" if cls == 0 else f"{100 * ev / tot:.0f}%"
    out.append(f"| {cls} {name} | {n} | {share} | {100 * nor / tot:.0f}% | {100 * nol / tot:.0f}% |")
bad = e.execute("select count(*), sum(p_pdg < 0), sum(p_pdg = 0), sum(p_pdg is not null) from readings_10min").fetchone()
out += ["", f"Downhole pressure (P-PDG): of {bad[3]:,} 10-minute means that hold a value, {bad[1]:,} are below zero and {bad[2]:,} are exactly zero. "
        "Downhole pressure in a producing well should be well above zero, so these look like a dead or disconnected gauge (our reading, not stated "
        "in the dataset). A model asked for an average pressure would have to notice this, so the control question uses temperature (A08) instead.", ""]
open(sys.argv[3], "w").write("\n".join(out) + "\n")
print("\n".join(out))
