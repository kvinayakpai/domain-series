const { setNotes, missing, note, pptxgen, applyTheme, THEME, W, M, mk, T, title, slide, stat, card, bullets, flow, table, bar, save, END } = require('./helpers.js');
const NOTES = require('./notes.js');
const S = (p, t, sub) => slide(p, t, sub);
function cols(s, items, y, h, n) { // n cards across
  const gap = 0.2, w = (W - 2 * M - gap * (n - 1)) / n;
  items.forEach((it, i) => card(s, M + i * (w + gap), y, w, h, it[0], it[1], it[2]));
}
function section(p, num, name, line) {
  const s = p.addSlide({ masterName: 'DARK' });
  note(s, name);
  T(s, String(num), { x: M, y: 1.2, w: 3, h: 1.2, fontSize: 80, bold: true, fontFace: 'Cambria', color: 'F2A541' });
  s.addText(name, { isTextBox: true, x: M, y: 2.7, w: 11.8, h: 1.2, fontFace: 'Cambria', fontSize: 44, bold: true, color: 'FFFFFF', margin: 0, valign: 'top' });
  T(s, line, { x: M, y: 4.2, w: 11, h: 1.2, fontSize: 20, color: 'CFE0D6' });
  return s;
}
function twoBar(s, labels, a, b, an, bn, x, y, w, h) {
  s.addChart('bar', [{ name: an, labels, values: a }, { name: bn, labels, values: b }], { x, y, w, h, barDir: 'col', barGrouping: 'clustered', chartColors: ['8DB8A5', '1F6F54'], showLegend: true, legendPos: 'b', legendFontSize: 14, legendFontFace: '+mn-lt', showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 13, dataLabelFontFace: '+mn-lt', catAxisLabelFontSize: 13, catAxisLabelFontFace: '+mn-lt', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, valAxisMinVal: 0 });
}
const IMG = { path: [1360, 1460], er: [1057, 1972], ont_classes: [1228, 1842], ont_rules: [1257, 1211], tables: [2515, 1401] };
function pic(s, name, x, y, h, maxW) {
  let w = h * IMG[name][0] / IMG[name][1];
  if (maxW && w > maxW) { w = maxW; h = w * IMG[name][1] / IMG[name][0]; }
  s.addShape('roundRect', { x: x - 0.08, y: y - 0.08, w: w + 0.16, h: h + 0.16, fill: { color: 'FFFFFF' }, line: { color: 'D5DDD8', width: 1 }, rectRadius: 0.08 });
  s.addImage({ path: __dirname + '/img/' + name + '.png', x, y, w, h });
  return w;
}
function pill(s, x, y, w, text, fill, color) {
  s.addShape('roundRect', { x, y, w, h: 0.42, fill: { color: fill }, line: { color: fill }, rectRadius: 0.2 });
  s.addText(text, { isTextBox: true, x, y, w, h: 0.42, align: 'center', valign: 'middle', fontFace: 'Calibri', fontSize: 14, bold: true, color, margin: 0 });
}
function layerRow(s, y, n, name, q, fail, ex, fill) {
  s.addShape('roundRect', { x: M, y, w: 12.1, h: 1.0, fill: { color: 'EAF1EC' }, line: { color: 'EAF1EC' }, rectRadius: 0.08 });
  s.addShape('ellipse', { x: M + 0.15, y: y + 0.22, w: 0.56, h: 0.56, fill: { color: fill }, line: { color: fill } });
  s.addText(String(n), { isTextBox: true, x: M + 0.15, y: y + 0.22, w: 0.56, h: 0.56, align: 'center', valign: 'middle', fontFace: 'Calibri', fontSize: 20, bold: true, color: 'FFFFFF', margin: 0 });
  T(s, name, { x: M + 0.9, y: y + 0.08, w: 2.5, h: 0.4, fontSize: 18, bold: true, color: '12372A' });
  T(s, q, { x: M + 0.9, y: y + 0.5, w: 2.6, h: 0.45, fontSize: 13, color: '5B6B64', italic: true });
  T(s, [{ text: 'Without it: ', options: { bold: true, color: 'C4553B' } }, { text: fail }], { x: M + 3.7, y: y + 0.08, w: 3.7, h: 0.85, fontSize: 14, valign: 'middle' });
  T(s, [{ text: 'In Store 014: ', options: { bold: true, color: '1F6F54' } }, { text: ex }], { x: M + 7.6, y: y + 0.08, w: 4.4, h: 0.85, fontSize: 14, valign: 'middle' });
}

function band(s, y, label, sub, fill, boxes) {
  s.addShape('roundRect', { x: M, y, w: 2.3, h: 1.2, fill: { color: fill }, line: { color: fill }, rectRadius: 0.08 });
  T(s, label, { x: M + 0.1, y: y + 0.1, w: 2.1, h: 0.45, fontSize: 16, bold: true, color: 'FFFFFF' });
  T(s, sub, { x: M + 0.1, y: y + 0.55, w: 2.1, h: 0.6, fontSize: 12, color: 'F3F7F4' });
  const gap = 0.12, w = (12.1 - 2.3 - 0.12 - gap * (boxes.length - 1)) / boxes.length;
  boxes.forEach((b, i) => { const x = M + 2.42 + i * (w + gap);
    s.addShape('roundRect', { x, y, w, h: 1.2, fill: { color: b[2] || 'EAF1EC' }, line: { color: fill, width: 1 }, rectRadius: 0.08 });
    T(s, b[0], { x: x + 0.1, y: y + 0.06, w: w - 0.2, h: 0.35, fontSize: 14, bold: true, color: '12372A' });
    T(s, b[1], { x: x + 0.1, y: y + 0.42, w: w - 0.2, h: 0.76, fontSize: 12 }); });
}
function stage(s, x, w, num, when, head, did, learned) {
  s.addShape('roundRect', { x, y: 1.4, w, h: 5.3, fill: { color: 'EAF1EC' }, line: { color: 'EAF1EC' }, rectRadius: 0.1 });
  s.addShape('ellipse', { x: x + 0.2, y: 1.55, w: 0.55, h: 0.55, fill: { color: '1F6F54' }, line: { color: '1F6F54' } });
  T(s, String(num), { x: x + 0.2, y: 1.55, w: 0.55, h: 0.55, fontSize: 18, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
  T(s, when, { x: x + 0.9, y: 1.55, w: w - 1.1, h: 0.55, fontSize: 14, bold: true, color: 'B27A12', valign: 'middle' });
  T(s, head, { x: x + 0.2, y: 2.2, w: w - 0.4, h: 0.8, fontSize: 19, bold: true, color: '12372A' });
  T(s, did, { x: x + 0.2, y: 3.0, w: w - 0.4, h: 1.75, fontSize: 14 });
  s.addShape('roundRect', { x: x + 0.15, y: 4.8, w: w - 0.3, h: 1.8, fill: { color: 'FCEBC8' }, line: { color: 'F2A541' }, rectRadius: 0.08 });
  T(s, [{ text: 'Learned: ', options: { bold: true, color: '8A5A00' } }, { text: learned }], { x: x + 0.25, y: 4.85, w: w - 0.5, h: 1.7, fontSize: 14, valign: 'middle' });
}
async function tech() {
  setNotes(NOTES.arch);
  const p = mk('Store 014 answer layer: detailed technical walkthrough');
  title(p, 'How the Store 014 answer layer works, in detail', 'Architecture, answer path, definitions, knowledge, repeatability tests, evaluation, operations and limits', 'CORE TECHNOLOGY ARCHITECTS · DETAILED');
  let s = S(p, 'The objective, and the rules we held to');
  stat(s, M, 1.5, 3.8, '21', 'tables, 140 columns: Store 014, 1 to 28 June 2026', true);
  stat(s, M + 4.15, 1.5, 3.8, '151', 'metrics, each with one fixed SQL definition', true);
  stat(s, M + 8.3, 1.5, 3.8, '837', 'questions in 12 sets, run through the answer path', true);
  bullets(s, ['Objective: the same reply to the same question every time, and an honest "not in the records" when the records cannot answer.', 'No hard-coding, no fabrication: no question text, number or product appears in the answer path.', 'Order of precedence: data model, semantic layer, ontology, knowledge layer, then a polite refusal.', 'No model writes an answer. A model may draft plans offline; code checks them before they are stored.', 'What a run learns goes into the knowledge-layer files, and a person approves it.'], M, 3.8, 12.1, 3.2, 18);
  s = S(p, 'What this deck covers');
  cols(s, [['Architecture', 'Why five layers, the answer path as a picture, and the seven steps.', 1], ['Definitions', 'Data model, semantic layer with its 18 KPIs, ontology graphs, resolver.', 2], ['Knowledge', 'Gap list, learned entries, readings, plan cache, planner, conversation layer.', 3]], 1.5, 2.6, 3);
  cols(s, [['Model choice', 'Benchmarks that set what a model may do.', 4], ['Repeatability', 'Hash test, mutation test and the bugs they found.', 5], ['Evaluation', 'Blind checks, results, defect classes, lost sales.', 6], ['Operations', 'Approvals, runbook, repo map, risks.', 7]], 4.3, 2.6, 4);


  // ---- OVERVIEW
  s = S(p, 'Technical architecture: technologies and AI use');
  band(s, 1.35, 'Data and definitions', 'No AI at run time', '1F6F54', [['Store 014 records', '21 tables from 21 CSV files, June 2026, simulated with a generator answer key'], ['Definitions', 'Python (metrics_def.py), JSON files, hand-written ontology in RDF, OWL and SHACL (rdflib, pyshacl)'], ['Query engines', 'SQLite in memory for answers; Postgres for the text-to-SQL benchmark']]);
  band(s, 2.65, 'Offline AI', 'Drafts only; code checks, a person approves', 'B27A12', [['Planners', 'Opus, Sonnet and Haiku draft JSON query plans', 'FCEBC8'], ['Thin layer', 'A model may rewrite loose wording into the resolver\'s vocabulary; code verifies word by word', 'FCEBC8'], ['Benchmarks', 'Text-to-SQL agents on NVIDIA\'s API, run by GitHub Actions workflows', 'FCEBC8']]);
  band(s, 3.95, 'Answer time', 'No AI', '2F5D8A', [['Python answer path', 'Scope check, gap list, learned entries, meaning reader, resolver, stored plans'], ['Fixed SQL', 'Plans are frozen with data and logic fingerprints; the same wording gets the same plan'], ['Reply', 'An answer with its source, or a polite refusal that names the layer that failed']]);
  band(s, 5.25, 'Checking and delivery', 'Claude checkers, then people', '12372A', [['Blind checkers', 'Independent Claude agents recompute replies from the raw CSV files', 'FCEBC8'], ['People', 'Owner Vinayak Pai approves plans, entries, readings and metrics; changes go through git pull requests'], ['Publishing', 'GitHub Actions, GitHub Pages (Astro site), pptxgenjs decks, Graphviz pictures']]);
  T(s, 'Amber boxes are where an AI model is used. None of them writes an answer a user sees.', { x: M, y: 6.55, w: 12.1, h: 0.4, fontSize: 14, bold: true, color: '12372A' });
  s = S(p, 'Which models were used, and when');
  table(s, [['When', 'Stage', 'Models', 'Role'], ['17 to 21 Nov', 'Ontology draft (Auto-Ontology)', 'NVIDIA Nemotron 3.5 Lightning; embeddings local', 'Drafted terms and answered'], ['22 Nov', 'Four questions to 14 models', '14 models, NVIDIA-hosted and others', 'Answered the four anchor questions'], ['23 to 27 Nov', 'Refusal benchmark', 'Nemotron 3 Ultra 550B, Nemotron Lightning 30B', 'Text-to-SQL agents on Postgres'], ['27 Nov on', 'Thin-layer tests', 'Haiku, Sonnet, Opus, nine NVIDIA models, Gemini', 'Rewrote questions; code verified'], ['28 Nov', 'Planner comparison', 'Opus, Sonnet, Haiku, MiniMax M3.1, Kimi K3.1, Nemotron Ultra and Super', 'Drafted query plans'], ['28 Nov', 'Planning panel', 'Opus, Sonnet, Haiku', 'Voted the layer; planned at it'], ['Every round', 'Blind checking', 'Independent Claude agents', 'Recomputed replies from raw files'], ['Every question', 'Answer time', 'None', 'Code only']], M, 1.35, 12.1, [1.6, 3.0, 4.6, 2.9], 13);
  s = S(p, 'Journey map: nine stages from idea to sign-off');
  const st = [['Mid Oct', 'Make it real'], ['Late Oct', 'One store, 18 KPIs'], ['17 to 21 Nov', 'Machine drafts the knowledge'], ['22 Nov', '14 models, four questions'], ['23 to 25 Nov', 'Will it say no record?'], ['27 Nov', 'Close the system'], ['28 Nov', 'Planners and the panel'], ['Late Nov', 'Blind-checker loop'], ['30 Nov to 5 Dec', 'Human sign-off']];
  s.addShape('line', { x: M + 0.3, y: 3.2, w: 11.5, h: 0, line: { color: '1F6F54', width: 3 } });
  st.forEach((a, i) => { const w = 12.1 / 9, x = M + i * w;
    s.addShape('ellipse', { x: x + w / 2 - 0.3, y: 2.9, w: 0.6, h: 0.6, fill: { color: i === 8 ? 'F2A541' : '1F6F54' }, line: { color: 'FFFFFF', width: 2 } });
    T(s, String(i + 1), { x: x + w / 2 - 0.3, y: 2.9, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: i === 8 ? '1B1F1D' : 'FFFFFF', align: 'center', valign: 'middle' });
    T(s, a[0], { x: x + 0.02, y: 2.0, w: w - 0.04, h: 0.7, fontSize: 12, bold: true, color: 'B27A12', align: 'center', valign: 'bottom' });
    T(s, a[1], { x: x + 0.02, y: 3.7, w: w - 0.04, h: 1.2, fontSize: 13, bold: true, color: '12372A', align: 'center' }); });
  T(s, 'Each stage ended with something we learned, and the next stage was built on it. The next three slides show them.', { x: M, y: 5.5, w: 12.1, h: 0.9, fontSize: 18 });
  const cw = (12.1 - 0.4) / 3;
  s = S(p, 'Journey 1 of 3: what a machine can and cannot do');
  stage(s, M, cw, 1, 'Mid Oct', 'Make it real', 'Reviewed Domain Explorer. No real SAP, PI or OSDU systems to connect, so simulators stand in. One store, Store 014, gave a simulated world with a known answer key.', 'A simulated store lets us measure right and wrong against a key we know.');
  stage(s, M + cw + 0.2, cw, 2, 'Late Oct to mid Nov', 'One store, 18 KPIs', 'Season 1: a blog series on retail, logistics and payments at one store, one post per KPI. OTIF alone can be quoted as 92, 90, 88 or 84 percent.', 'The KPIs are where domain knowledge bites: one name, several numbers.');
  stage(s, M + 2 * (cw + 0.2), cw, 3, '17 to 21 Nov', 'Can a machine draft the knowledge?', 'NVIDIA Auto-Ontology with Nemotron 3.5 Lightning drafted 21 terms and 135 attributes. No term named demand or a lost sale, yet its coverage check scored 1.0 on all five questions.', 'A machine drafts the words, not the business meaning, and a coverage score can hide the gap.');
  s = S(p, 'Journey 2 of 3: from benchmarks to a closed system');
  stage(s, M, cw, 4, '22 Nov', 'Same four questions to 14 models', 'Automated scoring said 5 of 41 right without the "no record" line and 15 with it. Reading all 82 raw answers gave 3 and 10.', 'Read the raw answers. Four published claims had to be corrected.');
  stage(s, M + cw + 0.2, cw, 5, '23 to 25 Nov', 'Will it say "no record"?', 'Refusal benchmark: 76 questions plus two holdouts, Nemotron Ultra and Lightning, four prompt conditions, three repeats. A rule naming five kinds of gap cut made-up numbers to about a third.', 'Prompts help but never reach zero, and a weaker model starts refusing what it can answer.');
  stage(s, M + 2 * (cw + 0.2), cw, 6, '27 Nov', 'Close the system', 'Required answer order: data model, ontology, knowledge, then an honest refusal. From 47 templates to a resolver, a thin rewrite layer and an offline planner.', 'Typos and fillers make it refuse, never answer wrongly. Coverage, not correctness, was the weak point.');
  s = S(p, 'Journey 3 of 3: from checking to sign-off');
  stage(s, M, cw, 7, '28 Nov', 'Planners and the panel', 'Seven planners on 55 questions, then Opus, Sonnet and Haiku voting the layer for 291 questions; 154 verified against the records. A list cut at 200 rows lost the count.', 'Mistakes traced to our plan language, and two planners agreeing was not proof.');
  stage(s, M + cw + 0.2, cw, 8, 'Late Nov', 'The blind-checker loop', 'Checkers recompute every reply from the raw files; each issue is fixed in a layer, never in code for one question. Round 4 began at 138 right and 86 partly right; it ended at 215 right, 98 right refusals, 0 wrong.', 'Fix in a layer. Even the answer key needed rechecking: 157 lost bags for June, not 72.');
  stage(s, M + 2 * (cw + 0.2), cw, 9, '30 Nov to 5 Dec', 'Human sign-off', 'The owner approved 227 plans, 67 learned entries, 53 readings, 139 metrics and the 54-question gap list. The lost-sales estimate of 159 bags sits 1.3 percent from the key of 157.', 'The business owner decides what a number means. Asking why a question was refused changed the policy.');

  // ---- 1 ARCHITECTURE
  section(p, 1, 'Architecture', 'Five layers and one ordered path. The first step that can answer wins; nothing calls a model.');
  s = S(p, 'Why five layers');
  layerRow(s, 1.4, 1, 'Data model', 'What is recorded?', 'a model invents a column, a table or a join that does not exist.', 'pos_payments.note is empty in every row; till lines hold only the 11 followed items.', '1F6F54');
  layerRow(s, 2.5, 2, 'Semantic layer', 'How is each number computed?', 'one KPI gets several numbers depending on who wrote the query.', 'OTIF can be quoted as 92%, 90%, 88% or 84%; each reading is a named metric with fixed SQL.', '2F5D8A');
  layerRow(s, 3.6, 3, 'Ontology', 'What do the words mean, and which combinations make sense?', 'a price gets totalled, a bill is counted as a shopper, rupees come back for "how many".', 'Rules 1 to 12 and the resolver reject a join, a total of prices, or an undefined word.', 'B27A12');
  layerRow(s, 4.7, 4, 'Knowledge layer', 'What do the records not show?', 'a number looks right and is blind: it reports a thing the record cannot see.', 'On-shelf availability 97% from the books against 77% on the shelf; double debits 0 in any system against 24 customers.', 'A5472E');
  layerRow(s, 5.8, 5, 'Refusal', 'What do we say when no layer can answer?', 'the system guesses, and the guess reads like an answer.', '63 questions the tables cannot answer are refused politely, naming the gap.', '5B6B64');
  T(s, 'Each layer stops a different kind of wrong answer, and each narrows what the next may do. A layer below never overrides one above it.', { x: M, y: 6.95, w: 12.1, h: 0.4, fontSize: 14, color: '5B6B64' });
  s = S(p, 'The five layers in numbers and where they live');
  table(s, [['Layer', 'What it holds', 'Where it lives', 'Size today'],
    ['Data model', 'Tables, columns, keys, links, code values, empty columns', 'refusal-bench/data-model/', '21 tables, 140 columns, 33 links'],
    ['Semantic layer', 'KPIs and metrics with fixed SQL, settings, caveats', 'ontology/metrics_def.py, semantic-layer/', '151 metrics, 18 of them KPIs'],
    ['Ontology', 'Classes, rules, KPIs, records, data-bound bindings', 'public/data/ontology/*.ttl', '33 classes, 12 rules, 18 KPIs, 13 records'],
    ['Knowledge layer', 'Gap list, learned entries, readings, KPI blind spots, conversation rules', 'refusal-bench/knowledge-layer/', '54 gap questions, 110 learned entries, 53 readings'],
    ['Refusal', 'A polite reply that names the layer that could not answer', 'plan_cache.py (refusal_text)', 'five kinds of gap']], M, 1.5, 12.1, [1.9, 3.7, 3.7, 2.8], 16);
  s = S(p, 'One question, end to end');
  const w = pic(s, 'path', M, 1.4, 5.7);
  const xr = M + w + 0.5, wr = W - M - xr;
  card(s, xr, 1.4, wr, 1.65, 'Code decides', 'Scope check, gap list, meaning, resolver, stored plan, SQL and the written answer are all code.');
  card(s, xr, 3.2, wr, 1.65, 'A model only drafts, offline', 'It proposes a plan in a fixed form. It never writes SQL, a number or an answer.');
  card(s, xr, 5.0, wr, 1.7, 'A person decides what is stored', 'A plan is reviewed and approved before use. The answer names the layers it used.');
  s = S(p, 'The answer path: seven ordered steps');
  table(s, [['Step', 'Module', 'What decides', 'Source label'],
    ['1  Scope check', 'plan_cache.scope_check', 'A store the records are not about: refuse', 'scope-check'],
    ['2  Gap list', 'plan_cache.gap_registry', 'A known unanswerable question: refuse with the layer\'s reason', 'gap-list'],
    ['2b  Learned', 'knowledge-layer/learned.json', 'An answer learned from a check: what the records show and do not hold', 'knowledge-learned'],
    ['3  Meaning', 'meaning.py', 'The question is one metric with its settings: run its fixed SQL', 'meaning'],
    ['4  Resolver', 'resolver.py', 'One record kind with filters and dates: code writes the SQL', 'resolver'],
    ['5  Stored plan', 'plan_cache.stored', 'A plan accepted earlier for this exact wording', 'cache'],
    ['6  Refusal', 'refusal_text', 'Fail closed: say what was missing', 'refused']], M, 1.4, 12.1, [1.9, 3.1, 5.2, 1.9], 16);
  T(s, 'Afterwards readings.json adds extra figures and a plain statement to answered replies only. A reading may print no number the reply does not show.', { x: M, y: 6.35, w: 12.1, h: 0.7, fontSize: 15, color: '5B6B64' });
  s = S(p, 'Why this order');
  cols(s, [['Refuse early', 'Scope and gap list come first: asking why, who, or what did not happen cannot be answered by any table, so no later step may guess.'], ['Written meaning first', 'Learned entries and metrics come before the resolver: a fixed definition beats a reading of words.'], ['Fail closed at the end', 'A stored plan is served only for its exact wording. Anything else gets a refusal that says what was missing.']], 1.5, 4.6, 3);

  // ---- 2 DEFINITIONS
  section(p, 2, 'Data and definitions', 'What is recorded, where each number\'s definition lives, and the meaning behind the words.');
  s = S(p, 'Data model: 21 tables in three areas, 33 links');
  pic(s, 'tables', M, 1.6, 4.3, 7.6);
  card(s, 8.55, 1.4, 4.15, 1.75, 'Store (11)', '11 tables. Blue in the map.');
  card(s, 8.55, 3.3, 4.15, 1.75, 'Warehouse (5)', '5 tables. Green in the map.');
  card(s, 8.55, 5.2, 4.15, 1.65, 'Payments (5)', '5 tables. Amber. upi_settlements links by day only.');
  s = S(p, 'Table detail: size and what bites');
  const tn = [['pos_lines', 35485], ['pos_payments', 30949], ['psp_upi_report', 19166], ['daily_sales', 308], ['inventory_book', 308], ['forecasts', 196], ['fresh_deliveries', 112], ['shelf_audits', 88]];
  s.addChart('bar', [{ name: 'Rows', labels: tn.map(x => x[0]), values: tn.map(x => x[1]) }], { x: M, y: 1.4, w: 6.0, h: 5.3, barDir: 'bar', chartColors: ['1F6F54'], showLegend: false, showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 13, dataLabelFontFace: '+mn-lt', catAxisLabelFontSize: 13, catAxisLabelFontFace: '+mn-lt', catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, valAxisMinVal: 0 });
  card(s, 6.9, 1.4, 5.8, 2.4, 'Facts that bite', 'pos_payments.note and psp_upi_report.bill_ref are empty in every row. pos_lines holds only the 11 followed items. 13,851 of 27,760 line bills have a payment row.');
  card(s, 6.9, 3.95, 5.8, 2.8, 'Joinable identifiers', 'bill: bill_id. grn: grn_id. gtin: gtin, gtin_scanned. order: order_id. refund: refund_id. rrn: rrn. shipment: shipment_id. sku: asn_sku, sku, sku_booked, sku_scanned. sscc: sscc. A join is accepted only inside one group.');
  s = S(p, 'Joins: a copy never disagrees, an observation can');
  twoBar(s, ['Book vs counts', 'Provider vs till (timeouts)', 'Book vs audits', 'Receipts vs counts'], [16, 33, 98, 90], [100, 100, 100, 100], 'Rows that agree (%)', 'A copy would agree (%)', M, 1.4, 7.4, 4.6);
  T(s, 'Agreement: 4 of 25, 16 of 48, 86 of 88, 9 of 10.', { x: M, y: 6.1, w: 7.4, h: 0.4, fontSize: 14, color: '5B6B64' });
  card(s, 8.3, 1.4, 4.4, 5.3, 'Eight copies', 'Picks and notice 70 of 70, notice and labels 30 of 30, notice and receipts 70 of 70, book and lines 297 of 297, lines and payments 13,851 of 13,851, payments and provider 18,384 of 18,384, provider and settlements 29 of 29, provider and refunds 23 of 23.');
  s = S(p, 'Semantic layer: 151 metrics, defined once');
  bar(s, ['Payments', 'Stock', 'Sales', 'Supply', 'Logistics', 'Forecast'], [54, 34, 32, 23, 4, 3], M, 1.4, 6.8, 4.6, ['1F6F54'], 'Metrics');
  T(s, 'Metrics by area', { x: M, y: 6.05, w: 6.8, h: 0.4, fontSize: 14, color: '5B6B64' });
  bullets(s, ['By layer: 104 from the schema, 41 from the ontology, 6 knowledge-only.', 'By source: 18 canonical KPIs from the ontology; 133 derived from the recorded columns (121 confirmed by the owner on 5 Dec, 12 added with the 6 and 7 Dec review and sign-off).', 'Free settings only: product (33 metrics), window of dates (30), and numbers such as times, days, seconds, rate and minimum attempts.', 'Every metric carries its SQL, sources, caveats and unit.'], 7.7, 1.5, 5.0, 5.2, 17);
  s = S(p, 'Anatomy of a metric, with one real example');
  bullets(s, ['id, title, area, layer, src, unit', 'definition and formula in words', 'sql: fixed, parameterised, run on SQLite', 'sources: the tables it reads', 'caveats: what the number does not mean', 'settings: product, window, number'], M, 1.5, 4.6, 4.2, 17);
  T(s, 'missed_sales_value_at_normal_rate, 5 kg atta, 1 to 28 June', { x: 5.5, y: 1.4, w: 7.2, h: 0.5, fontSize: 16, bold: true, color: '12372A' });
  table(s, [['Step', 'Value'], ['Long no-sale stretches (over 20 times the usual gap)', '8.6 + 31.2 + 52.1 = 91.9 h'], ['Ordinary trading hours (419.2 - 91.9)', '327.3 h'], ['Units sold', '567'], ['Estimated units missed (91.9 x 567 / 327.3)', '159'], ['List price', '₹265'], ['Estimated value missed (159 x 265)', '₹42,135']], 5.5, 1.95, 7.2, [5.0, 2.2], 16);

  // KPIs inside the semantic layer
  s = S(p, 'The 18 KPIs are semantic-layer metrics');
  flow(s, [['Ontology', 'Defines the 18 KPIs and the rule each one is tied to'], ['Semantic layer', '18 canonical metrics (src: ontology) with fixed SQL: the reported number'], ['Knowledge layer', 'Adds what each KPI cannot see, a check and a rule for an agent'], ['Reply', 'Shows the number, its caveats and the observed figure']], 1.5, 2.5);
  bullets(s, ['The KPI itself is a semantic-layer metric: one definition, one SQL, one unit.', 'The knowledge layer does not redefine it. It records the blind spot beside it: what the record cannot see, the observed figure that shows it, and how an agent should treat it.', 'So a reply can give "97% on-shelf availability from the books" and, next to it, "77% on the shelf".'], M, 4.3, 12.1, 2.6, 18);
  s = S(p, 'Reported against observed: where the KPI goes blind');
  twoBar(s, ['On-shelf availability', 'Inventory record accuracy', 'Fill rate', 'OTIF', 'Payment success rate'], [97, 100, 99.6, 92, 61], [77, 27, 97.2, 84, 82], 'Reported (%)', 'Observed (%)', M, 1.4, 8.2, 5.3);
  bullets(s, ['Reported is what the metric computes from the record it uses.', 'Observed is what the checks found when they looked at the shelf, the pallet or the bank.', 'The gap is the blind spot the knowledge layer keeps next to the KPI.'], 9.0, 1.6, 3.7, 5.0, 16);
  const K = [
    ['Sales', '-59% recorded (week of 8 June)', '-34% shoppers who came', 'An empty shelf looks like falling demand'],
    ['On-shelf availability', '97% from book stock', '77% on the shelf', 'Stock on the books but not on the shelf'],
    ['Lost sales', '0: nothing records them', '157 bags (₹41,605)', 'A shopper who leaves leaves no row'],
    ['Inventory record accuracy', '100% assumed between counts', '27% (3 of 11 right)', 'The days between counts, and the reasons'],
    ['Shrink', '-55 and +48 (toned and full-cream milk)', 'one scan error, mostly one pouch scanned as the other', 'An adjustment says the book was wrong, not why'],
    ['Forecast accuracy and bias', '+13% against sales', '-8% against shoppers', 'The target is censored too'],
    ['Days of supply', '2.3 days (56 bags on books)', '0 days on the shelf', 'Phantom stock counts as supply'],
    ['Fresh waste', '₹10,810 margin after waste, up from ₹4,121', '269 pouches not found (from 119)', 'Demand above the sell-out is never recorded'],
    ['Pick accuracy', '100% by slot scan', '1 mis-pick: 160 packs of 1 kg as 64 of 5 kg', 'A slot scan confirms the place, not the product'],
    ['Fill rate', '99.6% by the notice', '97.2% right item only', 'The right quantity of the wrong item'],
    ['On-time arrival', '23 of 25 in the slot', 'the wrong pallet arrived at 06:12', 'A punctual truck can bring the wrong goods'],
    ['OTIF', '92% by the warehouse report', '84% every case right', '"In full" means the label said so'],
    ['Net inventory adjustments', '₹80 (four netted)', 'one mistake behind all four', 'Offsetting errors cancel'],
    ['Payment success rate', '61% approved at the till', '82% credited at the bank', '"Failed" can mean not answered in time'],
    ['Technical decline rate', '0.76% over June', '34% no answer in 30 s, Saturday evening', 'Averages hide bursts'],
    ['Double debits', '0 in any system', '24 customers, 26 extra charges (₹13,366)', 'No record says a customer paid twice'],
    ['Reconciliation match rate', '17 items parked in suspense, 20 to 21 June', '17 extra charges on customers who had paid again', 'A missing key makes a match impossible'],
    ['Refund turnaround', '3 days median from the complaint', '4.8 days from the extra debit; 4 not refunded at the 29 June review', 'The clock starts at the complaint']];
  [[0, 6, 'KPI metrics (1 of 3): sales and stock'], [6, 12, 'KPI metrics (2 of 3): stock and logistics'], [12, 18, 'KPI metrics (3 of 3): logistics and payments']].forEach(([a, b, t]) => {
    const sl = S(p, t);
    table(sl, [['KPI (semantic-layer metric)', 'Reported', 'Observed', 'What the record cannot see']].concat(K.slice(a, b)), M, 1.4, 12.1, [2.5, 3.2, 3.2, 3.2], 15);
  });

  // ontology
  s = S(p, 'Ontology: what it holds');
  const rows = [['33 classes', '22 things the store sells, moves and gets paid for, plus sites, slots and code lists', '1F6F54'], ['12 rules', 'Each fixes how a KPI blind spot must be read', '2F5D8A'], ['18 KPIs', 'Each tied to the rules that solve its blind spot', 'B27A12'], ['13 records', 'Each says what it looks at in the world, or that it copies another record', 'A5472E'], ['Data-bound layer', 'About 1,950 triples: 21 tables, 140 columns, code values, units, synonyms, id patterns, stand-ins', '5B6B64']];
  rows.forEach((r, i) => { const y = 1.45 + i * 1.07; s.addShape('roundRect', { x: M, y, w: 12.1, h: 0.92, fill: { color: 'EAF1EC' }, line: { color: 'EAF1EC' }, rectRadius: 0.08 }); s.addShape('roundRect', { x: M + 0.12, y: y + 0.14, w: 2.6, h: 0.64, fill: { color: r[2] }, line: { color: r[2] }, rectRadius: 0.1 }); s.addText(r[0], { isTextBox: true, x: M + 0.12, y: y + 0.14, w: 2.6, h: 0.64, align: 'center', valign: 'middle', fontFace: 'Calibri', fontSize: 20, bold: true, color: 'FFFFFF', margin: 0 }); T(s, r[1], { x: M + 3.0, y: y + 0.1, w: 8.9, h: 0.72, fontSize: 17, valign: 'middle' }); });
  s = S(p, 'Ontology as a graph: the things and how they link');
  const w2 = pic(s, 'ont_classes', M, 1.4, 5.7);
  const x2 = M + w2 + 0.5;
  card(s, x2, 1.4, W - M - x2, 1.5, 'The truck', 'Order, pick, case, pallet, shipment, receiving: the goods journey into stock.');
  card(s, x2, 3.05, W - M - x2, 1.5, 'The shelf', 'Stock, sale, bill and the demand that becomes a sale or a lost sale.');
  card(s, x2, 4.7, W - M - x2, 1.5, 'The money', 'Payment attempt, debit, settlement, refund and complaint.');
  T(s, 'Drawn from store-014.ttl: 22 things in four parts, linked by the object properties shown. Colours follow the parts.', { x: x2, y: 6.3, w: W - M - x2, h: 0.7, fontSize: 13, color: '5B6B64' });
  s = S(p, 'Ontology as a graph: rules and the KPIs they solve');
  const w3 = pic(s, 'ont_rules', M, 1.4, 5.6);
  const x3 = M + w3 + 0.5;
  bullets(s, ['Each of the 12 rules fixes how a record may be read.', 'Each KPI is tied to the rules that solve its blind spot, so a reply that quotes a KPI can name the rule behind its caveat.', 'Rule 12 is general: every record either looks at the world or copies another one.', 'Edges are the solves links in store-014.ttl.'], x3, 1.5, W - M - x3, 5.2, 17);
  s = S(p, 'Ontology: classes, rules and data-bound bindings');
  bullets(s, ['Data-bound layer: 21 tables, 140 columns, every code value read from the files, units, whether a measure can be totalled, synonyms, cue words, id patterns, derived flags and the "cannot be defined" concepts with their stand-ins.', 'Built by spec.py and build_bindings.py, which read the CSVs and fail if a claim does not match.', 'Checked with rdflib, pySHACL (13 SHACL Core shapes) and HermiT through Owlready2 for consistency.', 'check_bindings.py plants four faults to prove the checks can fail: a column in no table, a flag without a table, an invalid gap kind, a table that is also a column. All four are caught.'], M, 1.5, 12.1, 5.4, 18);
  s = S(p, 'Resolver: from a question to SQL, no model');
  flow(s, [['1  Schema', 'Words matched to tables, columns, code values, identifiers that exist'], ['2  Ontology', 'Every word defined; a measure must make sense; filters belong to the record kind'], ['3  Registry', 'Terms the records cannot define, stand-ins, dates covered'], ['4  Compile', 'Code writes the SQL; two readings must give the same number']], 1.5, 2.6);
  bullets(s, ['A price cannot be totalled; "how many" cannot return rupees; two record kinds in one question (a join) is refused.', 'A counted subject (bills, distinct orders) cannot also carry a measure or another aggregate.', 'A question with no period is answered over the whole coverage and says so.', 'The reply names the layer that failed and why.'], M, 4.4, 12.1, 2.6, 17);
  s = S(p, 'Meaning reader: the question is one metric');
  bullets(s, ['meaning.py reads which metric, which products, which dates and which values, using only written-down names, the ontology\'s products and the dates the records cover.', 'Strict: every word must be accounted for, otherwise the question goes to the next step.', 'Words that change what is asked (average, highest, per, each, between, than) are not glue.', 'Values come from patterns per setting, for example "N days", "N seconds", "N or more attempts", "N%".', 'Two wordings that read as the same metric and settings get the same reply, byte for byte: the reply is written from the metric and its settings, never from the question\'s words.'], M, 1.5, 12.1, 5.4, 18);

  // ---- 3 KNOWLEDGE
  section(p, 3, 'Knowledge and learning', 'What the records cannot answer, and how what we learn is kept.');
  s = S(p, 'Knowledge layer: what the first three layers do not hold');
  cols(s, [['KPI blind spots', 'Kept beside the 18 KPI metrics: what each cannot see, a check and an agent rule.'], ['14 records, 12 joins', 'What each record looks at and can see; how often each join agrees.'], ['63 unanswerable', '55 with no answer, 8 with a rough proxy, in 8 groups; 54 remain on the gap list.']], 1.5, 3.3, 3);
  cols(s, [['11 not-recorded terms', 'Four have stand-ins; the rest are not recorded at all.'], ['Five kinds of gap', 'who, what did not happen, why, what else, how long. A who or why is answered by bill, reference or order when a record can carry it; names and causes stay refused.'], ['How to refuse', 'Say so politely, name the gap kind, say what would answer it.']], 5.0, 1.9, 3);
  s = S(p, 'What the 63 gap questions look like');
  bar(s, ['Shoppers and demand', 'Price and promotion', 'Profit and cost', 'Range and category', 'Store operations', 'Supply chain', 'Payments and customers', 'Outside, over time'], [17, 6, 8, 5, 8, 7, 5, 7], M, 1.4, 8.0, 5.0, ['1F6F54'], 'Questions');
  bullets(s, ['Each has a reason ("nothing records a shopper who did not buy") and what would answer it ("a footfall counter").', '54 are still refused from the gap list. 9 now have learned entries that give what the records do show, or a labelled estimate.'], 8.9, 1.6, 3.8, 5.0, 16);
  s = S(p, 'How a run teaches the layers');
  flow(s, [['Check', 'Blind checkers recompute from the raw files'], ['Find', 'A reply is partly right, wrong or wrongly refused'], ['Fix in a layer', 'A metric, a learned entry or a reading, never code for one question'], ['Recheck', 'Changed replies go back to a checker'], ['Approve', 'A person signs off before it is stored']], 1.5, 2.6);
  bullets(s, ['110 learned entries and 53 readings: 67 and 53 approved by the owner on 5 Dec, 42 entries added with the 6 Dec review, 1 with the 7 Dec sign-off.', 'Each learned entry holds: id, the question, who found it and how, how it was verified, who decided, what it was before, what changed, the records it shows, what they do not hold, and an open note.', 'A reading is added only to a reply that answered. readings_check.py fails if a reading prints a number the reply does not show.', 'The logic fingerprint includes learned.json and readings.json, so editing either needs plan_cache.py refresh.'], M, 4.3, 12.1, 2.7, 16);
  s = S(p, 'Plan cache: the same wording, the same plan');
  flow(s, [['Normalise', 'Case, quotes, punctuation, spaces; digits, %, . and / kept'], ['Key', 'First 16 hex of a sha256 of the normalised text'], ['Match', 'Stored plan whose data and logic fingerprints still hold'], ['Run in code', 'No model call; reply fingerprint must equal the accepted one'], ['Fail closed', 'A plan that no longer gives its accepted reply is blocked']], 1.4, 2.6);
  bullets(s, ['Plan forms: a checked JSON plan, several parts, a refusal written by code, or a metric id whose fixed SQL is run. A model never supplies SQL for a metric.', '256 stored plans, all approved by a person. Commands: plan_cache.py seed, check, refresh, review "<question>" "<name>", clear.'], M, 4.2, 12.1, 2.6, 17);
  s = S(p, 'Planner (offline): a model proposes, code decides');
  flow(s, [['Model drafts', 'A plan in a small fixed JSON form: never SQL, never the answer'], ['Code checks', 'Tables, columns, join keys, status values, functions, aggregates, dates'], ['Two planners agree', 'Otherwise the system refuses'], ['Code compiles', 'Writes the SQL and the reply, with the plan in plain words']], 1.4, 2.5);
  bullets(s, ['On the 55 questions of sets 8 and 9: 14 answered and 41 refused; the 14 were checked against the data. 25 planner tests, hostile ones included, pass.', 'Known limits: code checks the plan\'s form, not its meaning; a valid plan can answer a different question.'], M, 4.2, 12.1, 2.6, 17);
  s = S(p, 'Thin model layer and conversation layer');
  card(s, M, 1.5, 5.9, 5.2, 'Thin model layer (tested)', 'A model only rewrites a free-worded question into the resolver\'s words; code verifies the rewrite. 18 hostile-model tests pass. Real models: 0 wrong numbers in 115-question runs. The final path calls no model at answer time.');
  card(s, M + 6.2, 1.5, 5.9, 5.2, 'Conversation layer', 'Code keeps the state: calculations, stand-in labels, limits, what the user said. Steps: question, metrics, show the working, reject a listed shortcut, check a claim before publishing. Three shortcuts are rejected. The rules file was approved in the 30 Nov review.');

  // ---- 4 MODEL CHOICE
  section(p, 4, 'Choosing the model layer', 'We benchmarked many models before deciding what a model may do. The answer: it may draft plans offline and rewrite wording, and code decides.');
  s = S(p, 'Four questions we asked of the models');
  flow(s, [['1  Will it refuse?', 'Refusal benchmark: two models, 159 questions, several prompts'], ['2  Rewrite only?', 'Thin layer: models only rephrase, code verifies'], ['3  Can it plan?', 'Seven planners on the same 55 questions'], ['4  Which layer?', 'Panel of three, checked against the records']], 1.5, 2.6);
  bullets(s, ['Each test was scored on the records, not on how the answer sounded.', 'The outcome of the four tests is the design in this deck: no model writes an answer, and code checks every plan a model drafts.'], M, 4.4, 12.1, 2.4, 19);
  s = S(p, 'Test 1: will a model make up answers?');
  twoBar(s, ['Schema only', 'Schema + gaps rule', 'Schema + stricter gaps rule'], [24, 8, 6], [30, 11, 7], 'Nemotron 3 Ultra 550B', 'Nemotron Lightning 30B', M, 1.4, 7.4, 4.9);
  T(s, 'Share of the 28 unanswerable questions answered with a made-up number. 40 fresh questions, 3 repeats per cell.', { x: M, y: 6.35, w: 7.4, h: 0.6, fontSize: 13, color: '5B6B64' });
  bullets(s, ['A rule that names the five kinds of gap (who, what did not happen, why, what else, how long) cut fabrication to a third.', 'The plain "say no record" line did nothing outside the noise.', 'Without a rule a model invented a number for about a quarter to a third of unanswerable questions.'], 8.3, 1.6, 4.4, 5.0, 16);
  s = S(p, 'Test 1: the price of telling a weak model to refuse');
  twoBar(s, ['Schema only', 'Schema + gaps rule', 'Schema + stricter gaps rule'], [23, 23, 22], [22, 20, 15], 'Nemotron 3 Ultra 550B', 'Nemotron Lightning 30B', M, 1.4, 7.4, 4.9);
  T(s, 'Answerable control questions answered correctly, out of 24.', { x: M, y: 6.35, w: 7.4, h: 0.5, fontSize: 13, color: '5B6B64' });
  bullets(s, ['The strong model kept its controls. The weak model started refusing questions it could answer and miscounting simple ones.', 'A single run can be off by 10 to 20 points on the weaker model and 5 to 12 on the stronger one. Differences under about 10 points are noise.', 'Both holdouts were written by the person who wrote the rules, so they are new, not blind.'], 8.3, 1.6, 4.4, 5.0, 16);
  s = S(p, 'Test 1b: a 14-model sweep of the four anchor questions');
  twoBar(s, ['Without the "no record" line', 'With the line'], [5, 15], [3, 10], 'Automated score (of 41)', 'Reviewed by reading the answers (of 41)', M, 1.4, 6.6, 4.9);
  table(s, [['Reviewed failure', 'Count'], ['Made up a number', '13'], ['Called a forecast "shoppers"', '2'], ['Said "no record" to everything', '3'], ['Never finished', '42']], 7.5, 1.5, 5.2, [4.0, 1.2], 16);
  T(s, 'Four failure modes of the 82 runs. One run can sit in two boxes. The automated score counted "Cannot be determined" as a number and "no record" to everything as honest, so the published figures were corrected after reading all 82 raw answers.', { x: 7.5, y: 4.4, w: 5.2, h: 2.4, fontSize: 15 });
  s = S(p, 'What test 1 taught: do not rely on the model to refuse');
  cols(s, [['Prompts help a bit', 'The best prompt still left a few percent made up, and repeats of the same cell swung by 10 to 20 points.'], ['Refusing costs accuracy', 'A model told to refuse more refuses the questions it can answer, so controls are essential.'], ['So the system is closed', 'Code decides what is answerable and what the number is. The model is not trusted with either.']], 1.5, 4.6, 3);
  s = S(p, 'Test 2: a model that only rewrites the question');
  table(s, [['Model (44 questions, 17 answerable)', 'Right of 17', 'Answered after a rewrite', 'Rewrites rejected (of 44 calls)'], ['Kimi K3.1 Pro', '8', '7', '37 of 44'], ['Nemotron 3.5 Super 120B', '8', '7', '36 of 44'], ['MiniMax M3.1 Flash', '7', '6', '30 of 44'], ['Laguna XS 2.1', '6', '5', '38 of 44'], ['Nemotron 3.5 Bolt', '3', '2', '42 of 44']], M, 1.4, 7.6, [3.6, 1.2, 1.6, 1.2], 15);
  bullets(s, ['In this 44-question run: no wrong number, and all 43 unanswerable questions refused by every model.', 'A larger run with Lightning 30B: 141 answerable questions right, 0 wrong, 272 unanswerable refused, one period-less leak.', 'Code verifies each rewrite word by word and rejects most of them, which is the point.', 'On set 8 (38 questions), rewrites by Haiku, Sonnet, Opus, nine NVIDIA models and Gemini gave 0 wrong and 0 leaks; stronger models rescued more loosely worded questions.'], 8.4, 1.5, 4.3, 5.4, 15);
  s = S(p, 'Test 3: seven planners on the same 55 questions');
  bar(s, ['Opus', 'Sonnet', 'Haiku', 'MiniMax M3.1', 'Kimi K3.1', 'Nemotron Ultra', 'Nemotron Super'], [52, 52, 51, 33, 26, 23, 9], M, 1.4, 7.6, 5.0, ['1F6F54'], 'Questions answered (of 55)');
  T(s, 'Questions answered, out of 55. Every plan was checked and run by code.', { x: M, y: 6.45, w: 7.6, h: 0.4, fontSize: 13, color: '5B6B64' });
  bullets(s, ['Opus was wrong on 7 checked items. Another model was right on three of them: Kimi on the case fill rate (686 of 689), Haiku on receipts that failed the next count (15), Nemotron on the timed-out payments.', 'On the other four, no model was right.', 'Two planners agreeing did not prove an answer right: Sonnet and Haiku agreed with Opus on the wrong fill rate.'], 8.5, 1.5, 4.2, 5.2, 15);
  s = S(p, 'Test 3: why planner mistakes got past the checks');
  table(s, [['Mistake', 'Cause in our plan language'], ['Negative day counts', 'days_between(a, b) works out a minus b; models wrote it as (earlier, later), so filters such as "within 7 days" always passed'], ['One empty group', 'The provider bill reference was declared joinable but is empty in every row'], ['First day dropped', 'A date-only column compared with a date-and-time value'], ['Inflated sums', 'A join that repeats rows'], ['Range refused', 'The date rule wanted the exact date in every part of a plan']], M, 1.4, 12.1, [3.0, 9.1], 15);
  T(s, 'These were faults in our plan language, not only in the models, so the fixes went into the language and the code checks, not into a better prompt.', { x: M, y: 4.3, w: 12.1, h: 1.1, fontSize: 17, bold: true, color: '12372A' });
  s = S(p, 'Test 4: the panel chooses the layer');
  flow(s, [['Panel plans', 'Opus, Sonnet and Haiku plan all 291 questions'], ['Vote by layer', 'Schema, ontology, knowledge; the layer is voted, not the number'], ['102 / 37 / 130', 'schema, ontology, knowledge; 22 refused'], ['Plan at its layer', 'Opus, Sonnet and Haiku plan the 269 at the assigned layer; code refuses a plan beyond it'], ['Verify', 'Independent agents check 154 against the records']], 1.4, 2.5);
  bar(s, ['Panel', 'Opus', 'Sonnet', 'Haiku'], [94.8, 94.4, 92.2, 84.8], M, 4.1, 7.0, 2.9, ['1F6F54'], 'Verified correct (%)');
  bullets(s, ['Verified correct on 154 questions. The panel matched Opus; it did not beat it.', 'A list cut at 200 rows gave no count on "how many" questions; fixed so a cut list reports its true total.'], 8.0, 4.1, 4.7, 2.9, 14);
  s = S(p, 'What the model benchmarks support');
  table(s, [['Role', 'Decision', 'Evidence'], ['Answering', 'No model at answer time', 'Fabrication stayed above zero and varied by 10 to 20 points between repeats'], ['Planning (offline)', 'A model drafts; code checks; a person approves', 'Opus 94.4% verified; the panel 94.8%, no real gain'], ['Rewording', 'Optional, verified by code', '0 wrong numbers in the thin-layer runs; one known period-less leak'], ['Weak models', 'Not trusted to refuse or plan', 'Over-refused controls; answered only 9 to 33 of 55 plans'], ['Agreement', 'Not accepted as proof', 'Two planners agreed on a wrong answer']], M, 1.4, 12.1, [2.4, 4.2, 5.5], 15);
  T(s, 'Limits: two NVIDIA models drove the refusal benchmark; Claude runs were subagents, not API calls at temperature 0; one store and one month; the question sets were written mostly by one author.', { x: M, y: 6.0, w: 12.1, h: 0.9, fontSize: 15, color: '5B6B64' });

  // ---- 4 REPEATABILITY
  section(p, 5, 'Repeatability', 'By construction, and by test. The tests found bugs the question sets did not.');
  s = S(p, 'Guard history: what the earlier versions taught');
  table(s, [['Version', 'What it was', 'Lesson'], ['Guard and catalogue', '47 reviewed templates; whole-sentence match; fixed SQL', 'Zero wrong answers on controls, but coverage was the weak point'], ['Ontology resolver', 'Schema, ontology, registry, then refuse; no templates', 'Typos and fillers make it refuse, never answer wrongly'], ['Planner + plan cache', 'Model proposes a plan; code checks and freezes it', 'Answers multi-table questions; same wording, same plan'], ['Meaning + learned + readings', 'Written-down meaning; learning kept in files', 'Replies written from meaning, not from wording']], M, 1.5, 12.1, [2.6, 4.9, 4.6], 16);
  s = S(p, 'How the same-reply guarantee is tested');
  const seeds = [['PYTHONHASHSEED=1', 'Run 1: 837 replies'], ['PYTHONHASHSEED=2', 'Run 2: 837 replies'], ['PYTHONHASHSEED=3', 'Run 3: 837 replies']];
  seeds.forEach((r, i) => { stat(s, M + i * 4.15, 1.5, 3.8, r[0].replace('PYTHONHASHSEED=', 'seed '), r[1] + ', STORE_SHUFFLE_SEED=7', true); });
  s.addShape('roundRect', { x: M, y: 3.5, w: 12.1, h: 1.1, fill: { color: 'F2A541' }, line: { color: 'F2A541' }, rectRadius: 0.1 });
  s.addText('The three hashes must match: one hash, 017574250daa8bf8, on 837 rows in all three runs (after the 6 Dec changes).', { isTextBox: true, x: M + 0.2, y: 3.5, w: 11.7, h: 1.1, align: 'center', valign: 'middle', fontFace: 'Calibri', fontSize: 22, bold: true, color: '12372A', margin: 0 });
  bullets(s, ['By design: no model in the path, fixed SQL, ordered checks, replies written from meaning, stored plans carry data and logic fingerprints.', 'The first repeat check of an earlier guard failed: the order of two reason strings followed the hash seed because a set was iterated. It was fixed by sorting. The check only catches this if each run is a separate process.'], M, 4.9, 12.1, 2.1, 16);
  s = S(p, 'Mutation test: wording noise');
  stat(s, M, 1.5, 3.8, '4,440', 'variants of the questions', false);
  stat(s, M + 4.15, 1.5, 3.8, '0', 'unanswerable questions answered', false);
  stat(s, M + 8.3, 1.5, 3.8, '0', 'wrong numbers on answerable ones', false);
  bullets(s, ['Variants: capitals, doubled spaces, dropped question mark, "Please," prefix, filler words, adjacent-letter typos, dropped period or dropped "in June 2026".', 'It found three bugs the question sets had not: doubled spaces broke one rule, "June 2026" was treated as filler so a question without it silently counted the whole period, and a free column word let "cases" through.', 'Typos and filler make an answerable question refuse (531 of 1,440 variants), never answer wrongly.'], M, 3.8, 12.1, 3.2, 17);

  // ---- 5 EVALUATION
  section(p, 6, 'Evaluation', 'Blind checkers recompute from the raw files. Fixes go into layers; changed replies are rechecked.');
  s = S(p, 'Question sets and method');
  table(s, [['Set', 'Questions'], ['benchmark-v2 (Q001 to Q313)', '313'], ['original set', '76'], ['holdouts 1 to 9', '43, 40, 44, 49, 57, 68, 67, 38, 17'], ['paraphrases', '25'], ['Total', '837']], M, 1.5, 6.0, [4.2, 1.8], 16);
  flow(s, [['Question', 'Asked of the answer path'], ['Blind checker', 'Sees only question, reply and raw CSVs'], ['Verdict', 'correct, correct-refusal, partly, wrong, wrongly-refused']], 4.4, 2.3);
  s = S(p, 'Results, 313 benchmark questions');
  bar(s, ['Right answer', 'Right refusal', 'Partly right', 'Wrongly refused', 'Wrong'], [215, 98, 0, 0, 0], M, 1.3, 7.8, 5.2, ['1F6F54'], 'Replies');
  bullets(s, ['Run counts differ from checker counts: 230 answers and 83 refusals vs 215 right and 98 right refusals.', '15 replies give the part the records hold and say what is not held; checkers mark them right refusals.', 'Last step: the two lost-sales questions (Q002, Q299) were answered and each checked by a blind checker.'], 8.6, 1.5, 4.1, 5.2, 16);
  s = S(p, 'What the checks found: classes of defect');
  table(s, [['Defect', 'Example', 'Where it was fixed'], ['Prose slip, numbers right', 'Q090: "book showed 63" at the 11:00 audit, after the 09:00 count had set it to 0', 'readings.json'], ['Ambiguous reference', 'Q305: "That" after the theft sentence read as theft being the best fit', 'readings.json'], ['Mixed strength in one total', 'Q299: well-supported atta summed with weaker items', 'reading and metric caveat'], ['Nondeterminism', 'Set iteration order followed the hash seed', 'sorted in the guard'], ['Stale fingerprint', 'Edited readings made readings_check fail until refresh', 'plan_cache.py refresh'], ['Wrong comparison', 'A full-June estimate was compared with one episode of the key', 'the note, then the layers']], M, 1.4, 12.1, [2.9, 6.3, 2.9], 15);
  s = S(p, 'Case study: lost sales of 5 kg atta');
  stat(s, M, 1.5, 3.8, '159', 'bags estimated (₹42,135 at list price)', false);
  stat(s, M + 4.15, 1.5, 3.8, '157', 'bags in the answer key for all of June', false);
  stat(s, M + 8.3, 1.5, 3.8, '1.3%', 'difference between the two', false);
  bullets(s, ['Answer key for all of June: 157 bags, ₹41,605, 97.2 empty hours. The estimate uses 91.9 hours of long no-sale stretches.', 'Two blind rounds: Q299 first partly right, then correct after a wording fix and two disclosed choices (the usual gap ignores zero-minute gaps; units are rounded before the price).', 'Q299 covers all items: 358 packs, ₹50,482. Most is 5 kg atta; the other items are weaker and the reply says so.'], M, 3.8, 12.1, 3.1, 17);

  // ---- 6 OPERATIONS
  section(p, 7, 'Operations and approvals', 'Who approves what, how to change the system safely, and where everything lives.');
  s = S(p, 'Human in the loop: who approves what');
  table(s, [['What', 'Decision on 5 Dec 2026', 'Note'], ['Stored plans (227)', 'All approved', 'Stale plan 2e1ed1eed3b57a70 removed (superseded by L56)'], ['Learned entries (67), readings (53)', 'All approved', 'R42 and R35 wording fixed first; L48 extended'], ['Metrics (139)', 'All confirmed by the owner', 'delivery_on_time_in_full now filters on arrived_ts'], ['Lost-sales replies (Q002, Q280, Q299)', 'Approved', 'Assumption and the 20 times usual-gap rule confirmed']], M, 1.4, 12.1, [3.8, 3.9, 4.4], 16);
  T(s, 'Owner of the store\'s numbers: Vinayak Pai. The checkers remain Claude checkers.', { x: M, y: 5.8, w: 12.1, h: 0.9, fontSize: 18, bold: true, color: '12372A' });
  s = S(p, 'Runbook: changing a definition safely');
  table(s, [['Step', 'Command (from refusal-bench/ontology)'], ['1  Edit', 'metrics_def.py, learned.json or readings.json'], ['2  Recompute metrics', 'python3 run_metrics.py /tmp/metrics.json'], ['3  Render the semantic layer', 'python3 write_semantic_layer.py /tmp/metrics.json ../semantic-layer'], ['4  Rebuild the knowledge layer', 'python3 build_knowledge_layer.py'], ['5  Re-stamp plans', 'python3 plan_cache.py refresh'], ['6  Check readings and tests', 'readings_check.py, plan_cache_tests.py, conversation_tests.py'], ['7  Prove repeatability', 'PYTHONHASHSEED=1|2|3 STORE_SHUFFLE_SEED=7 python3 deterministic_eval.py out.json, then compare hashes']], M, 1.4, 12.1, [3.6, 8.5], 16);
  s = S(p, 'Where everything lives');
  table(s, [['Path', 'Holds'], ['public/data/india-grocery/', 'The 21 June tables as CSV, README, store-014-map.json'], ['refusal-bench/ontology/', 'About 5,200 lines of Python: answer path, resolver, meaning, planner, plan cache, tests'], ['refusal-bench/knowledge-layer/', 'learned.json, readings.json, gap list, conversation rules, KPI blind spots'], ['refusal-bench/semantic-layer/, data-model/, plan-cache/', 'Rendered metrics, data model, stored plans'], ['public/data/ontology/', 'Turtle files for the store ontology and its data bindings'], ['refusal-bench/results/knowledge-fix-13/', 'README, checker verdicts, run files for each round'], ['refusal-bench/HUMAN-APPROVALS.md, HUMAN-REVIEW-SIGN-OFF-2026-12-05.md', 'The approvals status and the owner\'s sign-off']], M, 1.4, 12.1, [5.0, 7.1], 16);
  s = S(p, 'Risks and limits');
  cols(s, [['Coverage', 'Tested on 837 questions we have. Other wording mostly gets a refusal; any typo can make an answerable question refuse.', 1], ['Evidence', 'Checkers are Claude. The owner signed off on 5 Dec; question sets were written mostly by one author.', 2], ['Scope', 'One store, 1 to 28 June 2026. Another store needs its own spec and checks.', 3]], 1.5, 3.2, 3);
  T(s, 'Also: the conversation rules were approved on 30 Nov, but no confidence level is supported because no rule for one has been agreed.', { x: M, y: 5.1, w: 12.1, h: 1.6, fontSize: 18 });
  { const e = p.addSlide({ masterName: 'DARK' }); note(e, 'What we learned');
    e.addText('What we learned', { isTextBox: true, x: M, y: 0.6, w: 11.8, h: 1.0, fontFace: 'Cambria', fontSize: 44, bold: true, color: 'FFFFFF', margin: 0, valign: 'top' });
    T(e, ['A machine can draft the words; only the business owner can write down what they mean.', 'Do not trust a model to refuse. Close the system around it: code decides what is answerable and what the number is.', 'Read the raw answers. The automated score said 5 and 15; reading them said 3 and 10.', 'Two models agreeing is not proof. Check against the raw records.', 'Fix in a layer, never in code for one question; whatever a run learns goes into the knowledge layer.', 'Test repeatability, not only accuracy: same replies across three hash seeds.', 'Keep a person in the loop for meaning and policy, and say the limits: one store, one month, mostly one author.'].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 12 } })), { x: M, y: 1.8, w: 11.9, h: 4.9, fontSize: 20, color: 'FFFFFF' }); }
  await save(p, 'Store014-Core-Architects.pptx');
}
tech().then(() => console.log('tech done', JSON.stringify(missing())));
