# Store 014: fix, clear the cache, rerun all 313 (29 Nov 2026, second round)
Vinayak: "Fix what needs to be fixed, clear the cache, rerun all 313 questions, update the post". Files: `results/knowledge-fix-11/` (README, planning/, run files, check-313/).
- Fixed first, against the records: Q101 metric counts expired only; 9 more learned entries L08 to L16 (Q114, Q142, Q155, Q092, Q205, Q212, Q206, Q249, Q280); learned entries can carry their own "what the records do not hold" text; 6 new general metrics (94 in all: reorder_point_fit, units_by_hour, notice_lines_vs_dc_corrections with a 7-day rule for review, extra_debits_and_refunds, price_below_list, missed_sales_at_normal_rate); gap entry 1 corrected (2 of 8 audits empty). Q194 was already right (193). Q280 gets a ballpark (159 packs, 157 till lines) because the question asked for it; Q002/Q003 stay open.
- Cleared all 297 stored plans; 6 Claude agents planned the 196 questions that need a plan from the v4 instructions alone (35 "cannot"; checker refused none). 117 need no plan.
- Same replies in two seeds, shuffled rows, new records (0 blocked).
- Seven checkers on all 313: 138 right, 61 partly, 4 wrong, 100 right refusals, 10 wrongly refused. Of the 18 earlier wrong or wrongly refused: 13 right, 5 partly, none still wrong. New from re-planning: 14 (wrongly refused Q053, Q102, Q103, Q210, Q214, Q215, Q224, Q228, Q231, Q287; wrong Q144, Q154, Q202, Q209); 11 were right before the clear.
- Still partly: learned Q205, Q212, Q303.
- 0 of 252 stored plans reviewed by a person; the 16 learned replies are unreviewed.
- Post 220: new section on clearing again, step bullet with learned entries, update note; numbers picture redrawn; 326 site tests pass; deploy succeeded.
- Next in the loop: the 14 new errors; Q205/Q212 premise ("and 21 June"); keep approved plans apart from the cache.
