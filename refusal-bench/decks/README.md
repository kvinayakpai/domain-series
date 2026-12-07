# Store 014 decks (status: 6 Dec 2026, after the owner's sign-off of 5 Dec and the review decisions of 6 Dec)

Three decks that explain the Store 014 conversational layer:

- `Store014-Executive-Leadership.pptx`: what the test shows, what it does not, who approves.
- `Store014-Mid-Management.pptx`: process, results, review status, lost-sales case, risks and asks.
- `Store014-Core-Architects.pptx`: 65 slides on the five layers, answer path, semantic layer and KPIs, ontology graphs, knowledge layer, repeatability tests, evaluation and operations.

Figures match the repo after the 6 Dec review (`../HUMAN-REVIEW-APPLIED-2026-12-06.md`; sign-off of 5 Dec in `../HUMAN-REVIEW-SIGN-OFF-2026-12-05.md`): 150 metrics, 256 stored plans, 109 learned entries and 53 readings, all approved; three hash seeds give one hash (66a3f275b74916eb after the 5 Dec changes; f1d1a6c2e255e0a8 after the 6 Dec review changes) on 837 replies. They describe the state of branch `optional-fixes` (PR #100); if the numbers change, rebuild.

## Rebuild
The generators are in `src/` (pptxgenjs; `helpers.js` holds the shared theme and shapes). `src/img/` holds the pictures and the Graphviz sources used by the architects deck. Edit `src/build.js` (executive and mid-management) or `src/build_tech2.js` (architects); speaker notes are in `src/notes.js`, one entry per slide, then run `node build.js` and `node build_tech2.js` from a folder that has `pptxgenjs` installed. The theme is applied with the pptx skill's `apply_theme.js`; update that path in `helpers.js` if you use another environment.
