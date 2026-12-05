const pptxgen = require('pptxgenjs');
const { applyTheme } = require('/root/.claude/skills/synced/d8b79931-305e-452f-ba00-0b21be5005f7_0bdad186-0969-46f3-86aa-56d3dbbca31f/pptx/scripts/apply_theme.js');
const THEME = { name: 'Store014', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1B1F1D', lt1:'FFFFFF', dk2:'12372A', lt2:'EAF1EC', accent1:'1F6F54', accent2:'F2A541', accent3:'8DB8A5', accent4:'C4553B', accent5:'5B6B64', accent6:'D9E6DE', hlink:'1F6F54', folHlink:'5B6B64' } };
const W = 13.33, M = 0.6;
function mk(title) {
  const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = title; p.author = 'Vinayak (drafted with Claude)';
  const C = p.SchemeColor;
  p.defineSlideMaster({ title: 'DARK', background: { color: THEME.colors.dk2 }, objects: [], slideNumber: undefined });
  p.defineSlideMaster({ title: 'CONTENT', background: { color: 'FFFFFF' }, slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: '5B6B64', fontFace: 'Calibri' } });
  return p;
}
const T = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, fontFace: 'Calibri', color: '1B1F1D', margin: 0, valign: 'top' }, o));
function title(p, name, sub, kicker) {
  const s = p.addSlide({ masterName: 'DARK' });
  s.addText(name, { isTextBox: true, x: M, y: 1.9, w: 11.8, h: 1.8, fontFace: 'Cambria', fontSize: 44, bold: true, color: 'FFFFFF', margin: 0, valign: 'top' });
  T(s, sub, { x: M, y: 3.9, w: 11, h: 1.0, fontSize: 20, color: 'CFE0D6' });
  T(s, kicker, { x: M, y: 1.1, w: 11, h: 0.5, fontSize: 16, color: 'F2A541', bold: true });
  T(s, 'Store 014 conversational layer · 5 Dec 2026', { x: M, y: 6.7, w: 8, h: 0.4, fontSize: 12, color: '8DB8A5' });
  return s;
}
function slide(p, t, notes) { const s = p.addSlide({ masterName: 'CONTENT' }); s.addText(t, { isTextBox: true, x: M, y: 0.4, w: 12.1, h: 0.9, fontFace: 'Cambria', fontSize: 34, bold: true, color: '12372A', margin: 0, valign: 'middle' }); if (notes) s.addNotes(notes); return s; }
function stat(s, x, y, w, big, label, dark) {
  s.addShape('roundRect', { x, y, w, h: 1.9, fill: { color: dark ? '12372A' : 'EAF1EC' }, rectRadius: 0.12, line: { color: dark ? '12372A' : 'EAF1EC' }, objectName: 'stat card' });
  T(s, big, { x: x + 0.2, y: y + 0.2, w: w - 0.4, h: 0.9, fontSize: 44, bold: true, fontFace: 'Cambria', color: dark ? 'F2A541' : '1F6F54' });
  T(s, label, { x: x + 0.2, y: y + 1.1, w: w - 0.4, h: 0.7, fontSize: 18, color: dark ? 'FFFFFF' : '1B1F1D' });
}
function card(s, x, y, w, h, head, body, n) {
  s.addShape('roundRect', { x, y, w, h, fill: { color: 'EAF1EC' }, line: { color: 'EAF1EC' }, rectRadius: 0.1, objectName: 'card' });
  let ty = y + 0.2;
  if (n) { s.addShape('ellipse', { x: x + 0.2, y: y + 0.2, w: 0.5, h: 0.5, fill: { color: '1F6F54' }, line: { color: '1F6F54' } });
    T(s, String(n), { x: x + 0.2, y: y + 0.2, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' }); ty = y + 0.85; }
  T(s, head, { x: x + 0.2, y: ty, w: w - 0.4, h: 0.5, fontSize: 24, bold: true, color: '12372A' });
  T(s, body, { x: x + 0.2, y: ty + 0.65, w: w - 0.4, h: h - (ty - y) - 0.6, fontSize: 20 });
}
function bullets(s, items, x, y, w, h, size) {
  T(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 10 } })), { x, y, w, h, fontSize: size || 18 });
}
function flow(s, steps, y, h) {
  const n = steps.length, gap = 0.25, w = (W - 2 * M - gap * (n - 1)) / n;
  steps.forEach((st, i) => { const x = M + i * (w + gap);
    s.addShape('roundRect', { x, y, w, h, fill: { color: i === n - 1 ? 'F2A541' : '12372A' }, line: { color: '12372A' }, rectRadius: 0.1, objectName: 'flow step' });
    T(s, st[0], { x: x + 0.12, y: y + 0.12, w: w - 0.24, h: 0.5, fontSize: n >= 5 ? 16 : 18, bold: true, color: i === n - 1 ? '1B1F1D' : 'FFFFFF' });
    T(s, st[1], { x: x + 0.12, y: y + 0.65, w: w - 0.24, h: h - 0.75, fontSize: 15, color: i === n - 1 ? '1B1F1D' : 'DDEBE3' });
    if (i < n - 1) s.addText('›', { x: x + w - 0.02, y: y + h / 2 - 0.25, w: gap + 0.04, h: 0.5, fontSize: 22, bold: true, color: '1F6F54', align: 'center', margin: 0, isTextBox: true }); });
}
function table(s, rows, x, y, w, colW, fs) {
  const hdr = rows[0].map(c => ({ text: c, options: { bold: true, color: 'FFFFFF', fill: { color: '12372A' }, fontSize: fs || 16 } }));
  const body = rows.slice(1).map((r, i) => r.map(c => ({ text: c, options: { fontSize: fs || 16, fill: { color: i % 2 ? 'FFFFFF' : 'EAF1EC' } } })));
  s.addTable([hdr, ...body], { x, y, w, colW, fontFace: 'Calibri', color: '1B1F1D', border: { type: 'solid', color: 'D9E6DE', pt: 0.75 }, valign: 'middle', margin: [0.06, 0.1, 0.06, 0.1] });
}
function bar(s, labels, vals, x, y, w, h, colors, t) {
  s.addChart('bar', [{ name: t, labels, values: vals }], { x, y, w, h, barDir: 'col', chartColors: colors, showTitle: false, showLegend: false, showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 14, dataLabelColor: '1B1F1D', dataLabelFontFace: '+mn-lt',
    catAxisLabelColor: '1B1F1D', catAxisLabelFontSize: 13, catAxisLabelFontFace: '+mn-lt', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, valAxisMinVal: 0, invertedColors: colors });
}
async function save(p, f) { await p.writeFile({ fileName: f }); await applyTheme(f, THEME); }
const END = (p, head, lines) => { const s = p.addSlide({ masterName: 'DARK' }); s.addText(head, { isTextBox: true, x: M, y: 1.9, w: 11.8, h: 1.8, fontFace: 'Cambria', fontSize: 44, bold: true, color: 'FFFFFF', margin: 0, valign: 'top' });
  T(s, lines.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < lines.length - 1, paraSpaceAfter: 10 } })), { x: M, y: 3.5, w: 11.5, h: 3, fontSize: 22, color: 'FFFFFF' }); return s; };

// ============ EXECUTIVE ============
async function exec() {
  const p = mk('Store 014: an AI assistant that never gives two answers to one question');
  title(p, 'An assistant that gives one answer, every time', 'What the Store 014 test shows, what it does not, and what we need from you', 'EXECUTIVE BRIEFING');
  let s = slide(p, 'The result in three numbers', 'The system is tested on 313 questions about one store, and was rechecked by checkers who could not see how it works.');
  stat(s, M, 1.7, 3.8, '0', 'wrong answers on 313 benchmark questions', true);
  stat(s, M + 4.15, 1.7, 3.8, '3 of 3', 'repeat runs gave identical replies on all 837 questions asked', true);
  stat(s, M + 8.3, 1.7, 3.8, '313', 'of 313 replies right or rightly refused', true);
  bullets(s, ['A reply is either right, or a clear "this is not in the records".', 'No AI model writes any answer. A model only helped draft plans beforehand, and people check them.', 'The benchmark is the set we built the fixes on, so it does not yet show how it handles questions nobody has asked.'], M, 4.1, 12.1, 2.6, 20);
  s = slide(p, 'Why this matters to the business', 'A wrong number from an AI is expensive. An honest "not recorded" costs a phone call.');
  card(s, M, 1.7, 3.9, 4.6, 'Trust', 'Store managers and finance get the same number whoever asks, however it is worded. Each answer shows how it was found.');
  card(s, M + 4.1, 1.7, 3.9, 4.6, 'Control', 'The answer comes from fixed definitions we own (139 measures), not from a model\'s guess. Changing a definition changes every answer that uses it.');
  card(s, M + 8.2, 1.7, 3.9, 4.6, 'Honesty', 'When the records cannot answer, the system says what is missing. Example: it cannot say why a shelf was empty, only what the records show around it.');
  s = slide(p, 'How a question is answered', 'In order: the data model, the ontology, the knowledge we have learned, then an honest refusal. The model never writes the answer.');
  flow(s, [['1  Data model', 'What the store records: 25 files for June 2026'], ['2  Semantic layer', 'One fixed formula per measure: OTIF, takings, stock'], ['3  Ontology', 'What the words mean: a "bill", a "refund", a "stockout"'], ['4  Knowledge', 'Answers and rules learned from each test run'], ['5  Polite refusal', 'If none of the above can answer, say what is missing']], 1.9, 2.6);
  bullets(s, ['Each test run feeds what it found back into the knowledge layer, not into code.', 'A person reviews and approves; checkers recompute from the raw files.'], M, 4.8, 12.1, 1.6, 20);
  s = slide(p, 'Where we are after the checking rounds', 'Round 4 start: 138 right, 85 right refusals, 86 partly right, 4 wrongly refused. Now: 215, 98, 0 and 0.');
  bar(s, ['Right answer', 'Right refusal', 'Partly right', 'Wrongly refused', 'Wrong'], [215, 98, 0, 0, 0], M, 1.6, 7.6, 4.9, ['1F6F54', '8DB8A5', 'F2A541', 'C4553B', 'C4553B'], 'Replies');
  T(s, 'Checked by independent checkers recomputing from the raw records, 313 benchmark questions.', { x: M, y: 6.55, w: 7.6, h: 0.5, fontSize: 13, color: '5B6B64' });
  card(s, 8.6, 1.7, 4.1, 2.2, 'Started', '86 replies were only partly right and 4 wrongly refused, before the fourth round of fixes (138 right, 85 right refusals).');
  card(s, 8.6, 4.15, 4.1, 2.3, 'Now', 'No wrong replies and none wrongly refused. The lost-sales questions now give a labelled estimate.');
  s = slide(p, 'What it does not yet prove', 'We are not claiming it handles any question, only the ones we tested.');
  card(s, M, 1.7, 3.9, 4.6, 'Unseen questions', 'Asked in words we did not build on, it mostly says "not in the records". Safe, but not an answer.', 1);
  card(s, M + 4.1, 1.7, 3.9, 4.6, 'One store, one month', 'Store 014, 1 to 28 June 2026. A second store or month needs the same checking again.', 2);
  card(s, M + 8.2, 1.7, 3.9, 4.6, 'Checked by Claude', 'The owner signed off on 5 Dec, but the checkers are Claude and the test questions were written mostly by one author. Someone else\'s questions are still to come.', 3);
  s = slide(p, 'Who approves: people in the loop', 'Signed off on 5 Dec 2026 by Vinayak Pai, the named owner of the store\'s numbers.');
  table(s, [['What', 'Decision on 5 Dec', 'Note'], ['Stored plans (227)', 'All approved', 'One stale plan removed'], ['Learned entries (67) and readings (53)', 'All approved', 'Two small wording fixes applied first'], ['Measures (139)', 'All confirmed by the owner', 'One filter fixed to match its description'], ['Lost-sales questions (Q002, Q280, Q299)', 'Approved: labelled estimate (159 bags, about ₹42,135)', 'Assumption and 20x usual-gap rule confirmed'], ['Questions with no period', 'Keep answering over the full coverage', 'The dates used are printed']], M, 1.6, 12.1, [3.8, 3.9, 4.4], 15);
  T(s, 'Decision made: Vinayak Pai owns the store\'s numbers and signed off the knowledge layer. The checkers remain Claude checkers.', { x: M, y: 6.0, w: 12.1, h: 0.9, fontSize: 18, bold: true, color: '12372A' });
  END(p, 'What happens next', ['Test on questions written by someone other than the builders before any wider use.', 'Repeat the repeat-run test on another machine and Python version.', 'Decide whether to extend to a second store or month.']);
  await save(p, 'Store014-Executive-Leadership.pptx');
}
// ============ MID MANAGEMENT ============
async function mid() {
  const p = mk('Store 014 conversational layer: delivery and review status');
  title(p, 'How we got to zero wrong answers, and what is left', 'Process, results, review backlog and the decisions in front of us', 'MID-LEVEL MANAGEMENT');
  let s = slide(p, 'What was built', 'A no-model answer path for questions about Store 014 (one store, June 2026, 25 record files).');
  card(s, M, 1.7, 3.9, 2.4, 'Semantic layer', '139 measures, one fixed formula each: 18 from the ontology, 121 derived and confirmed by the owner.');
  card(s, M + 4.1, 1.7, 3.9, 2.4, 'Knowledge layer', '67 learned entries and 53 readings, all approved: what a run found goes here, not into code.');
  card(s, M + 8.2, 1.7, 3.9, 2.4, 'Refuses honestly', 'A gap list of questions the records cannot answer, with what is missing.');
  card(s, M, 4.3, 3.9, 2.3, 'Stored plans', '227 stored plans give the same steps every time; all approved by the owner on 5 Dec.');
  card(s, M + 4.1, 4.3, 3.9, 2.3, 'Replies are repeatable', 'Three runs, different seeds, shuffled rows: identical output on all 837 replies.');
  card(s, M + 8.2, 4.3, 3.9, 2.3, 'Checked blind', 'Checkers recompute from the raw files without seeing the system.');
  s = slide(p, 'How we worked: a loop until no wrong replies', 'Each round found issues, fixed them in a layer, and went back to the blind checkers.');
  flow(s, [['1  Blind check', 'Checkers recompute every reply from the raw files'], ['2  Find issues', 'Partly right, wrongly refused, wrong'], ['3  Fix in a layer', 'New measure, learned entry or reading; never code for one question'], ['4  Recheck', 'Changed replies go back to the checkers until each passes'], ['5  Repeat test', 'Three runs, one hash']], 1.9, 2.6);
  bullets(s, ['Rule from the start: do not hard-code, fabricate, hallucinate or cheat.', 'A test fails if a reading prints a number the reply does not show.'], M, 4.9, 12.1, 1.6, 19);
  s = slide(p, 'Progress across the fourth round');
  table(s, [['', 'Start of round 4', 'Now'], ['Right answers', '138', '215'], ['Right refusals', '85', '98'], ['Partly right', '86', '0'], ['Wrongly refused', '4', '0'], ['Wrong', '0', '0']], M, 1.6, 7.6, [3.0, 2.2, 2.4], 18);
  T(s, 'After your approvals review was applied, 27 changed replies were checked again: 18 right, 7 right refusals, 2 partly right. Both were wording slips (Q090, Q305), now fixed and approved.', { x: 8.6, y: 1.7, w: 4.1, h: 3.5, fontSize: 16 });
  T(s, 'Run counts differ from checker counts: 230 answers and 83 refusals vs 215 right and 98 right refusals. 15 replies answer the part the records hold and say what they do not; the checkers count those as right refusals.', { x: M, y: 5.2, w: 12.1, h: 1.3, fontSize: 14, color: '5B6B64' });
  s = slide(p, 'Review status: signed off', 'Everything on the review list was signed off on 5 Dec 2026 by Vinayak Pai.');
  table(s, [['Item', 'Count', 'Reviewed', 'Outcome'], ['Stored plans', '227', '227', 'All approved; one stale plan removed'], ['Learned entries', '67', '67', 'All approved'], ['Readings', '53', '53', 'All approved after two wording fixes'], ['Measures', '139', '139', '18 canonical, 121 confirmed by the owner'], ['Gap list', '54', 'Approved as is', 'Revisit when new question families are added']], M, 1.7, 12.1, [2.5, 1.1, 2.7, 5.8], 16);
  s = slide(p, 'Lost sales of 5 kg atta: now answered', 'Q002 and Q299 ask for June lost sales. They were refused; they now give a labelled estimate, as Q280 does.');
  stat(s, M, 1.9, 3.9, '159', 'bags (about ₹42,135 at list price): our labelled estimate', false);
  stat(s, M + 4.1, 1.9, 3.9, '157', 'bags: the data generator\'s answer key for all of June', false);
  stat(s, M + 8.2, 1.9, 3.9, '1.3%', 'difference between the two', false);
  bullets(s, ['Changed after Vinayak asked why the questions were still refused; the 30 Nov review had kept them as refusals.', 'A checker found both replies correct. Q299 adds the other items and says they are weaker.', 'Approved by Vinayak Pai on 5 Dec, with the assumption (ordinary rate of sale in the long stretches) and the 20 times usual-gap rule.'], M, 4.1, 12.1, 2.5, 19);
  s = slide(p, 'Risks and limits');
  card(s, M, 1.6, 3.9, 4.9, 'Coverage', 'Tested on 313 benchmark questions (837 across all sets). Questions in new wording mostly get a refusal.', 1);
  card(s, M + 4.1, 1.6, 3.9, 4.9, 'Checker bias', 'Checkers are Claude. The owner has now signed off everything on the list, but no one outside the builders has written test questions.', 2);
  card(s, M + 8.2, 1.6, 3.9, 4.9, 'Scope', 'One store, 1 to 28 June 2026. Reproducibility was tested on one machine and one Python version.', 3);
  END(p, 'Asks of this group', ['Agree a test with questions written by someone else.', 'Repeat the hash test on another machine and Python version.', 'Decide when to scope a second store or month.']);
  await save(p, 'Store014-Mid-Management.pptx');
}
// ============ ARCHITECTS ============
async function arch() {
  const p = mk('Store 014 conversational layer: architecture');
  title(p, 'A no-model answer path, built to be repeatable', 'Layers, answer path, determinism guarantees, tests and open items', 'CORE TECHNOLOGY ARCHITECTS');
  let s = slide(p, 'Design rule: the model never writes an answer', 'Order of precedence set by the owner: schema and data model, ontology, knowledge layer, polite refusal. A model may draft plans offline; people check them.');
  flow(s, [['Data model', 'Tables and columns of 25 June 2026 CSV files'], ['Semantic layer', '139 metrics with fixed SQL, settings (product, window, number), caveats'], ['Ontology', '22 things, 12 rules: what the words mean'], ['Knowledge layer', 'learned.json, readings.json, gap list, conversation rules'], ['Refusal', 'Names what the records lack']], 1.8, 2.3);
  bullets(s, ['Anything a run learns goes into the knowledge layer files, not into code.', 'No question text, number or SKU is hard-coded in the answer path.', 'Test harness replaces the model call with an assertion: any model call fails the run.'], M, 4.4, 12.1, 2.3, 18);
  s = slide(p, 'The answer path', 'deterministic_answer.answer() runs the same ordered checks for every question.');
  flow(s, [['Scope check', 'Is it about Store 014?'], ['Gap list', 'Known unanswerable?'], ['Learned', 'learned.json: metrics + settings, reading, also_show'], ['Meaning', 'One metric or record named'], ['Resolver', 'Binds the words to the schema'], ['Stored plan', 'Cached plan, fingerprinted'], ['Refusal', 'Polite, with what is missing']], 1.7, 2.4);
  bullets(s, ['Readings (readings.json) are appended to answered replies: a plain statement of what the figures show.', 'readings_check.py fails if a reading contains a number the reply does not print.', 'The decision is "answer" or "no_record"; each reply carries its source (cache, learned, gap-list, resolver, meaning, scope-check).'], M, 4.4, 12.1, 2.3, 17);
  s = slide(p, 'Semantic layer', 'Metrics are declared once in metrics_def.py; each carries its SQL, definition, caveats and sources.');
  table(s, [['Field', 'Role'], ['id, title, area, layer, src', 'Identity and where the metric comes from'], ['definition, formula, sql', 'The fixed definition and the computation'], ['sources, caveats, unit, agg', 'Which tables; what the number does not mean; units'], ['settings', 'product, window (dates only), number: the only free parameters']], M, 1.7, 7.4, [2.6, 4.8], 16);
  card(s, 8.3, 1.7, 4.4, 4.6, 'Counts', '139 metrics: 18 from the ontology, 121 derived from recorded columns (owner confirmed 5 Dec). Example check: table_join_agreement recomputes the 12 table joins and matches the stored map (8 copies, 4 observations).');
  s = slide(p, 'Why it is repeatable, and how we test it', 'Determinism comes from the design; the test makes sure nothing slipped in.');
  card(s, M, 1.7, 3.9, 3.0, 'By design', 'No model in the path. Fixed SQL. Ordered checks. Stored plans stamped with a logic fingerprint (includes learned.json and readings.json).');
  card(s, M + 4.1, 1.7, 3.9, 3.0, 'By test', 'Three processes with PYTHONHASHSEED 1, 2, 3 and STORE_SHUFFLE_SEED=7 run all 837 replies. Output hashes must match.');
  card(s, M + 8.2, 1.7, 3.9, 3.0, 'Latest result', 'All three hashes: eb88d15bbe6268b7 on 837 rows, after the 5 Dec changes.');
  T(s, 'After editing learned.json or readings.json, run plan_cache.py refresh: the fingerprint changes, and a stale one makes readings_check report false failures.', { x: M, y: 5.0, w: 12.1, h: 1.2, fontSize: 15, color: '5B6B64' });
  s = slide(p, 'Evaluation: blind checkers and a repair loop', 'Accuracy is measured against the raw CSVs, not against the system.');
  flow(s, [['Blind recompute', 'Checkers read only the CSVs, never the code'], ['Verdict', 'correct, correct-refusal, partly, wrong, wrongly-refused'], ['Fix in a layer', 'Metric, learned entry or reading'], ['Recheck', 'Until each reply\'s current wording is verified'], ['Hash check', 'Same output on all 837']], 1.8, 2.3);
  table(s, [['Run', 'Right', 'Right refusal', 'Partly', 'Wrongly refused', 'Wrong'], ['Round 4 start (313)', '138', '85', '86', '4', '0'], ['Round 4 end (313)', '213', '98', '0', '2', '0'], ['After approvals review (27 changed)', '18', '7', '2', '0', '0'], ['Lost sales (2 replies)', '2', '0', '0', '0', '0']], M, 4.4, 12.1, [4.2, 1.4, 1.9, 1.4, 1.9, 1.3], 14);
  s = slide(p, 'Review state of the stored knowledge', 'Review status is tracked per artefact; changes after a review move an item back to unreviewed.');
  bar(s, ['Plans reviewed', 'Plans unreviewed', 'Entries reviewed', 'Entries unreviewed', 'Readings reviewed', 'Readings unreviewed'], [144, 84, 14, 53, 2, 51], M, 1.6, 8.2, 5.0, ['1F6F54', 'F2A541', '1F6F54', 'F2A541', '1F6F54', 'F2A541'], 'Count');
  T(s, 'A plan is approved with plan_cache.py review "<question>" "<name>" and survives plan_cache.py clear. 228 plans, 67 learned entries and 53 readings.', { x: 9.1, y: 1.8, w: 3.6, h: 3.5, fontSize: 15 });
  s = slide(p, 'Known limits and failure modes');
  card(s, M, 1.6, 3.9, 4.9, 'Coverage', 'Meaning is read only for questions naming one metric or record kind. Other wordings fall to refusal. No test yet on questions outside the 837.', 1);
  card(s, M + 4.1, 1.6, 3.9, 4.9, 'Evidence', 'Tested on one machine and Python version. Checkers can disagree. Lost sales is an estimate (159 bags for 5 kg atta; the key says 157), not a record.', 2);
  card(s, M + 8.2, 1.6, 3.9, 4.9, 'Scope', 'One store, 1 to 28 June 2026. Two planner tests about "arithmetic between columns" and "join by day" fail on main as before our changes.', 3);
  END(p, 'Open technical items', ['Run the planner tests that fail and settle where arithmetic and date joins belong.', 'Test unseen wordings and a second store or month.', 'Repeat the hash test on another machine and Python version.', 'Have people review readings and high-risk plans, and confirm the lost-sales estimate assumption.']);
  await save(p, 'Store014-Core-Architects.pptx');
}
(async () => { await exec(); await mid(); console.log('done'); })();
