# Answer by meaning: results

The answer path with no model at answer time (`ontology/deterministic_answer.py`), after the fixes of 29 Nov 2026. Every number in post 220 is counted from these files by `ontology/post_numbers.py`.

| File | What it is |
|---|---|
| `run-1.json`, `run-2.json` | All 837 questions in the test files, two runs with different hash seeds. Identical. |
| `shuffled-rows.json` | The same with every record file's rows stored in a shuffled order. Identical to `run-1.json`. |
| `order-test-before-fix.json` | The 14 replies that changed with shuffled rows before the planner fixed the row order. |
| `new-records.json`, `new-records-run-1/2.json` | The records with every row dated 28 June removed (`ontology/new_records_test.py`), two runs. Identical; no stored plan blocked. |
| `fresh-rewordings-input.json` | 50 benchmark questions picked at random (seed 20261129), each reworded twice by a Claude agent that had not seen the system. |
| `fresh-new-questions-input.json` | 40 new questions written by a Claude agent from the records' README and file columns only. |
| `fresh-replies-first-pass.json` | The replies on the first run. |
| `fresh-replies-second-pass.json`, `fresh-replies.json` | After one fix found by the first run (a stand-in note stopped the meaning reader, against the rule that the knowledge layer gives notes, not a veto), and the final run, which only adds a covered-dates note to two answers. |
| `fresh-verdicts-new.json` | A third Claude agent's check of the 40 new-question replies against the CSV files. |
| `check-313/` | Every one of the 313 current benchmark replies (`replies-0..6.json`, from `run-1.json`) checked against the CSV files by seven Claude agents that did not see the system (`checker-prompt.txt`); verdicts in `verdicts-0..6.json`. Post 220's numbers picture is drawn from these by `scripts/images/flow-path-numbers.mjs`. |
| `fresh-test.json` | The summary: no rewording gave a different number; 76 of 100 rewordings were refused although the original wording is answered; 2 of 40 new questions answered (both right), 38 refused (30 of them answerable). |
