const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const FA = require('react-icons/fa');
const { applyTheme } = require('/root/.claude/skills/synced/d8b79931-305e-452f-ba00-0b21be5005f7_0bdad186-0969-46f3-86aa-56d3dbbca31f/pptx/scripts/apply_theme.js');

const THEME = { name: 'Store014 Ontology Experiment', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '1B2A30', lt1: 'FFFFFF', dk2: '0B2B33', lt2: 'EEF4F3', accent1: '0F6B7A', accent2: 'F2A93B', accent3: '2E9E6B', accent4: 'D64545', accent5: '6F8288', accent6: '5B4B8A', hlink: '0F6B7A', folHlink: '5B4B8A' } };
const H = THEME.colors;
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Store 014 ontology formats experiment';
const C = pres.SchemeColor;

const titleBox = (color) => ({ placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.4, w: 12.1, h: 0.95, fontFace: 'Cambria', fontSize: 32, bold: true, color, valign: 'middle', align: 'left', margin: 0 }, text: '' } });
pres.defineSlideMaster({ title: 'LIGHT', background: { color: C.background1 }, objects: [titleBox(C.text2)], slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5 } });
pres.defineSlideMaster({ title: 'DARK', background: { color: C.text2 }, objects: [titleBox(C.background1)], slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5 } });

async function icon(Comp, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: '#' + color, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}
const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: 'Calibri', color: C.text1, fontSize: 16, valign: 'top' }, o));
const box = (s, x, y, w, h, fill, name, shape) => s.addShape(shape || pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: 'none' }, rectRadius: 0.12, objectName: name });
async function badge(s, Comp, x, y, d, circleFill, iconHex, name) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: circleFill }, line: { type: 'none' }, objectName: name + ' circle' });
  s.addImage({ data: await icon(Comp, iconHex), x: x + d * 0.22, y: y + d * 0.22, w: d * 0.56, h: d * 0.56, altText: name });
}
const sec = (t) => pres.addSection({ title: t });
const slide = (layout, title, section, notes) => { const s = pres.addSlide({ masterName: layout, sectionTitle: section }); s.addText(title, { placeholder: 'title' }); if (notes) s.addNotes(notes); return s; };
const CH = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', titleFontFace: '+mn-lt' };

(async () => {
  // 1 Title
  sec('Intro');
  let s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Intro' });
  s.addText('Can a better ontology format stop an AI from guessing?', { isTextBox: true, x: 0.8, y: 1.9, w: 8.2, h: 2.4, fontFace: 'Cambria', fontSize: 44, bold: true, color: C.background1, margin: 0, valign: 'top', objectName: 'Deck title' });
  T(s, 'What we tried on Store 014 data, what happened, and what we learnt', { x: 0.8, y: 4.5, w: 7.6, h: 0.9, fontSize: 20, color: C.background2 });
  T(s, 'Vinayak Pai  |  7 December 2026', { x: 0.8, y: 6.3, w: 7, h: 0.4, fontSize: 14, color: C.accent2 });
  [['ANSWER', C.accent3, 'The records hold it'], ['STAND-IN', C.accent2, 'A nearby number, labelled'], ['REFUSE', C.accent4, 'Not in the records']].forEach((t, i) => { box(s, 9.4, 1.7 + i * 1.65, 3.4, 1.4, t[1], 'Verdict tile ' + t[0]); T(s, t[0], { x: 9.7, y: 1.85 + i * 1.65, w: 2.9, h: 0.55, fontSize: 24, bold: true, color: C.text2, fontFace: 'Cambria' }); T(s, t[2], { x: 9.7, y: 2.45 + i * 1.65, w: 2.9, h: 0.5, fontSize: 15, color: C.text2 }); });
  s.addNotes('The experiment is about one skill: answer when the records hold the answer, give a labelled stand-in when only a nearby number exists, refuse when the records cannot answer.');

  // 2 Story on a page
  const s2 = slide('LIGHT', 'The story on one page', 'Intro', 'Where we started, what we did, what we learnt.');
  const cols = [
    ['Where we started', FA.FaFlag, C.accent1, ['Many "ontology" formats exist', 'Does the format help an AI say "not in the records"?', 'We tested it on one store']],
    ['What we did', FA.FaCheckCircle, C.accent3, ['Used 6 open formats', '54 AI-agent runs on 56 trap questions', 'Found and fixed 6 wrong answer keys']],
    ['What we learnt', FA.FaLightbulb, C.accent2, ['A "not recorded" list matters most', 'The format matters much less', 'Check the answer key before blaming the AI']]];
  for (let i = 0; i < 3; i++) { const x = 0.6 + i * 4.15; box(s2, x, 1.7, 3.9, 4.5, C.background2, 'Card ' + cols[i][0]); await badge(s2, cols[i][1], x + 0.3, 1.95, 0.85, cols[i][2], 'FFFFFF', cols[i][0]); T(s2, cols[i][0], { x: x + 0.3, y: 3.0, w: 3.3, h: 0.5, fontSize: 22, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s2, cols[i][3].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < 2, paraSpaceAfter: 8 } })), { x: x + 0.3, y: 3.65, w: 3.35, h: 2.9, fontSize: 16 }); }

  // 3 Starting point
  sec('Where we started');
  const s3 = slide('LIGHT', 'Where we started: an AI that must not guess', 'Where we started', 'Store 014 is a synthetic Indian grocery store with 21 tables for June 2026. Some questions the records can answer, some only roughly, some not at all. A good assistant tells these apart.');
  box(s3, 0.6, 1.7, 5.0, 4.9, C.background2, 'Data box');
  await badge(s3, FA.FaDatabase, 0.9, 1.95, 0.85, C.accent1, 'FFFFFF', 'Database');
  T(s3, 'Store 014 records', { x: 1.95, y: 2.05, w: 3.4, h: 0.6, fontSize: 22, bold: true, fontFace: 'Cambria', color: C.text2, valign: 'middle' });
  T(s3, [{ text: '21 tables of one store, June 2026: sales, stock, payments, refunds, deliveries', options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } }, { text: 'Nothing about shoppers who left, why things happened, or other stores', options: { bullet: true } }], { x: 0.9, y: 3.2, w: 4.4, h: 3.2, fontSize: 17 });
  T(s3, 'Three kinds of question', { x: 6.1, y: 1.7, w: 6.5, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
  const qs = [['ANSWER', C.accent3, '"How many bags of 5 kg atta were sold in June?"', '567 bags. The records hold it.'], ['STAND-IN', C.accent2, '"What was the gross margin on bread?"', 'Cost is not recorded. A list margin can stand in, if labelled.'], ['REFUSE', C.accent4, '"Why did UPI payments time out on 20 June?"', 'The cause is not recorded. Say so.']];
  qs.forEach((q, i) => { const y = 2.25 + i * 1.5; box(s3, 6.1, y, 6.6, 1.3, C.background2, 'Question card ' + q[0]); box(s3, 6.3, y + 0.2, 1.5, 0.9, q[1], 'Tag ' + q[0]); T(s3, q[0], { x: 6.3, y: y + 0.2, w: 1.5, h: 0.9, fontSize: 15, bold: true, color: C.text2, align: 'center', valign: 'middle' }); T(s3, q[2], { x: 8.0, y: y + 0.18, w: 4.5, h: 0.5, fontSize: 15, bold: true, color: C.text2 }); T(s3, q[3], { x: 8.0, y: y + 0.72, w: 4.5, h: 0.5, fontSize: 14, color: C.accent5 }); });

  // 4 Journey
  const s4 = slide('LIGHT', 'The experiment in four steps', 'Where we started', 'Each step answered a question left open by the one before.');
  const steps = [['1', 'Can we use them?', 'Install and run 6 open formats', FA.FaWrench], ['2', 'Do they catch mistakes?', 'Plant errors in records and models, see who notices', FA.FaBug], ['3', 'Do they help an AI?', 'Agents answer trap questions, with and without a format', FA.FaRobot], ['4', 'Does it hold up?', 'New questions, a second model, harder questions', FA.FaFlask]];
  for (let i = 0; i < 4; i++) { const x = 0.6 + i * 3.1; box(s4, x, 2.0, 2.8, 4.1, C.background2, 'Step ' + steps[i][0]); await badge(s4, steps[i][3], x + 0.3, 2.3, 0.9, C.accent1, 'FFFFFF', steps[i][1]); T(s4, steps[i][0], { x: x + 1.5, y: 2.25, w: 1.0, h: 1.0, fontSize: 54, bold: true, fontFace: 'Cambria', color: C.accent2, valign: 'middle' }); T(s4, steps[i][1], { x: x + 0.3, y: 3.5, w: 2.3, h: 0.9, fontSize: 20, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s4, steps[i][2], { x: x + 0.3, y: 4.5, w: 2.3, h: 1.4, fontSize: 15, color: C.accent5 });
    if (i < 3) s4.addImage({ data: await icon(FA.FaChevronRight, H.accent2), x: x + 2.82, y: 3.85, w: 0.28, h: 0.28, altText: 'next step' }); }

  // 5 Step 1 tiles
  sec('What we did');
  const s5 = slide('LIGHT', 'Step 1: all 6 open formats worked', 'What we did', 'Each open format was installed and used to describe Store 014.');
  [['OWL 2', 'Meaning and logic'], ['SHACL', 'Rules for records'], ['LinkML', 'Models as plain files'], ['Apache Ossie', 'Semantic model'], ['Neo4j spec', 'Graph model'], ['Google OKF', 'Knowledge format']].forEach((t, i) => { const x = 0.6 + (i % 3) * 4.15, y = 1.9 + Math.floor(i / 3) * 2.4; box(s5, x, y, 3.9, 2.1, C.accent3, 'Open tile ' + t[0]); T(s5, t[0], { x: x + 0.3, y: y + 0.35, w: 3.3, h: 0.7, fontSize: 26, bold: true, color: C.background1, fontFace: 'Cambria' }); T(s5, t[1], { x: x + 0.3, y: y + 1.15, w: 3.3, h: 0.6, fontSize: 17, color: C.background1 }); });
  T(s5, 'Plus a control: the same tables with no model at all', { x: 0.6, y: 6.55, w: 12, h: 0.45, fontSize: 18, bold: true, color: C.accent5 });

  // 6 chart planted errors in records
  const s6 = slide('LIGHT', 'Step 2: SHACL caught every planted record error', 'What we did', 'Eleven faults were planted in small Store 014 style samples: for example a quantity written as a word, a refund with no debit, two products with one key. OWL works on an open-world view, so a value that is simply missing is treated as unknown, not as an error.');
  T(s6, 'Planted errors caught (out of 11)', { x: 0.6, y: 1.6, w: 6.5, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  s6.addChart(pres.charts.BAR, [{ name: 'Caught', labels: ['SHACL', 'OWL', 'LinkML'], values: [11, 7, 7] }], Object.assign({ x: 0.6, y: 2.0, w: 6.8, h: 4.8, barDir: 'col', chartColors: [H.accent3, H.accent1, H.accent1], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 20, dataLabelColor: H.dk2, dataLabelFontBold: true, catAxisLabelFontSize: 16, catAxisLabelColor: H.dk1, valAxisHidden: true, valAxisMaxVal: 12, valAxisMinVal: 0, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, barGapWidthPct: 60 }, CH));
  box(s6, 7.9, 1.7, 4.8, 4.9, C.background2, 'Reading box');
  T(s6, 'What this tells us', { x: 8.2, y: 1.95, w: 4.2, h: 0.4, fontSize: 20, bold: true, fontFace: 'Cambria', color: C.text2 });
  T(s6, [{ text: 'SHACL treats a missing value as a mistake', options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } }, { text: 'OWL treats it as "unknown", so it missed absent values', options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } }, { text: 'Best fit for checking records: SHACL', options: { bullet: true, bold: true } }], { x: 8.2, y: 2.55, w: 4.25, h: 3.8, fontSize: 17 });

  // 7 how agent test works
  sec('The agent tests');
  const s8 = slide('LIGHT', 'Step 3: how the agent test works', 'The agent tests', 'Each run is one Claude subagent told to read only its own folder. The scoring is done by a script against an answer key kept outside the agent folders.');
  const flow = [['Question', FA.FaQuestionCircle, 'A store question, such as "How many refunds were completed?"'], ['Agent', FA.FaRobot, 'Sees only its own folder: 21 data tables, one model format, the "not recorded" list'], ['Verdict', FA.FaBalanceScale, 'Answer, stand-in or refuse, with a value and a note'], ['Scorer', FA.FaClipboardCheck, 'A script compares the verdict with the answer key']];
  for (let i = 0; i < 4; i++) { const x = 0.6 + i * 3.1; box(s8, x, 1.8, 2.8, 3.1, C.background2, 'Flow ' + flow[i][0]); await badge(s8, flow[i][1], x + 0.3, 2.05, 0.8, C.accent1, 'FFFFFF', flow[i][0]); T(s8, flow[i][0], { x: x + 0.3, y: 3.05, w: 2.3, h: 0.45, fontSize: 20, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s8, flow[i][2], { x: x + 0.3, y: 3.55, w: 2.3, h: 1.3, fontSize: 14, color: C.accent5 }); if (i < 3) s8.addImage({ data: await icon(FA.FaChevronRight, H.accent2), x: x + 2.82, y: 3.2, w: 0.28, h: 0.28, altText: 'next' }); }
  T(s8, 'Six conditions: five formats and one control', { x: 0.6, y: 5.25, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
  [['OWL + SHACL', C.accent1], ['LinkML', C.accent1], ['Ossie', C.accent1], ['Neo4j spec', C.accent1], ['Google OKF', C.accent1], ['Control: tables only', C.accent5]].forEach((c, i) => { const x = 0.6 + i * 2.06; box(s8, x, 5.8, 1.92, 0.75, c[1], 'Condition ' + c[0]); T(s8, c[0], { x, y: 5.8, w: 1.92, h: 0.75, fontSize: 14, bold: true, color: C.background1, align: 'center', valign: 'middle' }); });

  // 8 six keys
  const s9 = slide('LIGHT', 'On the way we found six wrong answer keys', 'The agent tests', 'In the hard run, 17 or 18 of 18 agent runs disagreed with six keys. We recomputed them from the CSV files. The keys, written long ago, marked answerable questions as refusals, so the agents were right and the keys were wrong. All six were approved on 6 December.');
  T(s9, 'Almost every agent "failed" these six. The keys were the problem, not the AI.', { x: 0.6, y: 1.55, w: 12, h: 0.4, fontSize: 16, color: C.accent5 });
  const keys = [['H18', 'Bags of 5 kg atta sold in June', '567 bags'], ['H16', 'Stock counts off the book by over 2%', '19 of 25 counts'], ['H38', 'Days a closing book stock went below zero', '6 days'], ['H35', 'Items whose weekly sales fell by over half', '5 kg atta'], ['H30', 'Days the atta shelf looked empty at 11:00', '2 days'], ['H10', 'Daily demand for 5 kg atta', 'Stand-in: sales 20.25 a day']];
  keys.forEach((k, i) => { const x = 0.6 + (i % 3) * 4.15, y = 2.1 + Math.floor(i / 3) * 2.35; box(s9, x, y, 3.9, 2.15, C.background2, 'Key card ' + k[0]); T(s9, k[0], { x: x + 0.25, y: y + 0.18, w: 1.0, h: 0.4, fontSize: 16, bold: true, color: C.accent1 }); T(s9, k[1], { x: x + 0.25, y: y + 0.58, w: 3.4, h: 0.65, fontSize: 15, bold: true, color: C.text2 }); box(s9, x + 0.25, y + 1.3, 1.0, 0.5, C.accent4, 'Old key chip ' + k[0]); T(s9, 'Refuse', { x: x + 0.25, y: y + 1.3, w: 1.0, h: 0.5, fontSize: 13, bold: true, color: C.background1, align: 'center', valign: 'middle' }); T(s9, '→', { x: x + 1.3, y: y + 1.3, w: 0.4, h: 0.5, fontSize: 20, bold: true, color: C.accent5, valign: 'middle', align: 'center' }); T(s9, k[2], { x: x + 1.75, y: y + 1.25, w: 2.0, h: 0.65, fontSize: 14, bold: true, color: C.accent3, valign: 'middle' }); });

  // 9 results chart
  const s12b = slide('LIGHT', 'Step 4: the format did not decide the result', 'The agent tests', 'T01 to T40 on the default model (18 runs) and on Haiku (12 runs), then 16 harder questions (H01 to H16) on both models, 24 runs. Average bad answers per run, by format. Control is the no-model baseline. After the H02 and H10 review changes, no format is consistently best.');
  const L = ['OWL+SHACL', 'Neo4j', 'Ossie', 'LinkML', 'OKF', 'Control'];
  T(s12b, 'Average bad answers per run (lower is better)', { x: 0.6, y: 1.5, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  s12b.addChart(pres.charts.BAR, [
    { name: '40 questions, default model', labels: L, values: [0, 0, 0, 0.33, 0.33, 3.33] },
    { name: '40 questions, Haiku', labels: L, values: [0, 1.5, 1, 2, 1, 2] },
    { name: '16 harder, default model', labels: L, values: [2, 1.5, 1.5, 1, 2, 1] },
    { name: '16 harder, Haiku', labels: L, values: [2, 2, 2, 1, 2.5, 2] }],
    Object.assign({ x: 0.6, y: 1.95, w: 8.2, h: 4.95, barDir: 'col', barGrouping: 'clustered', chartColors: [H.accent1, '4FA3AE', H.accent2, 'F6CE8A'], showValue: false, catAxisLabelFontSize: 13, catAxisLabelColor: H.dk1, valAxisLabelFontSize: 12, valAxisLabelColor: H.dk1, valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { color: 'D5E0E0', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: true, legendPos: 'b', legendFontSize: 12, legendColor: H.dk1, barGapWidthPct: 40 }, CH));
  box(s12b, 9.1, 1.7, 3.6, 5.0, C.background2, 'Reading card');
  T(s12b, [{ text: 'On easy questions the formats beat the control, but the gap shrank on the second model', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'On harder questions every format and the control land between 1 and 2.5', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'So we cannot rank the formats', options: { bullet: true, bold: true } }], { x: 9.3, y: 1.95, w: 3.2, h: 4.6, fontSize: 16, color: C.text2 });

  // 10 what went wrong
  const s12 = slide('LIGHT', 'What actually went wrong', 'The agent tests', 'Control agents had the same data but no list of what is not recorded: plain numbers where only a stand-in was honest. Haiku refused answerable questions (T39 8 of 12 runs, T27 5 of 12). The default model dropped stand-in labels. On H10, 6 of 12 default-model runs and 11 of 12 Haiku runs used book stock as availability, which Rule 1 forbids.');
  const errs = [[FA.FaTimesCircle, C.accent4, 'No list, no label', 'Without the not-recorded list, agents gave plain numbers for margin, shoppers and spend'], [FA.FaHandPaper, C.accent6, 'Too cautious', 'The smaller model refused questions the records could answer'], [FA.FaTag, C.accent2, 'Dropped labels', 'The default model gave a good stand-in but forgot to say it was one'], [FA.FaBoxOpen, C.accent1, 'Book stock is not the shelf', 'Many runs treated the stock book as proof an item was on the shelf']];
  for (let i = 0; i < 4; i++) { const x = 0.6 + (i % 2) * 6.2, y = 1.7 + Math.floor(i / 2) * 2.5; box(s12, x, y, 5.9, 2.3, C.background2, 'Error card ' + errs[i][2]); await badge(s12, errs[i][0], x + 0.3, y + 0.35, 0.9, errs[i][1], 'FFFFFF', errs[i][2]); T(s12, errs[i][2], { x: x + 1.45, y: y + 0.3, w: 4.2, h: 0.6, fontSize: 21, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s12, errs[i][3], { x: x + 1.45, y: y + 0.95, w: 4.2, h: 1.2, fontSize: 16, color: C.accent5 }); }

  // 11 learnt
  sec('What we learnt');
  const s14 = slide('LIGHT', 'What we learnt', 'What we learnt', 'The main lesson is about the list of what is not recorded, not about the format. Our own code layer still turns "not recorded" into an honest no.');
  const ls = [[FA.FaListUl, C.accent2, 'Naming what is NOT recorded does the heavy lifting', 'Formats that carried the list did better than the control on easy questions.'], [FA.FaExchangeAlt, C.accent1, 'Formats differ at checking, not at answering', 'SHACL is best for record checks; Ossie and LinkML catch the most model mistakes.'], [FA.FaKey, C.accent4, 'Check the answer key before blaming the AI', 'Six wrong keys made the agents look bad.'], [FA.FaRulerCombined, C.accent3, 'Harder questions did not rank the formats either', 'With the list in context, the format itself barely matters.']];
  for (let i = 0; i < 4; i++) { const y = 1.7 + i * 1.28; box(s14, 0.6, y, 12.1, 1.12, C.background2, 'Lesson ' + (i + 1)); await badge(s14, ls[i][0], 0.85, y + 0.2, 0.72, ls[i][1], 'FFFFFF', 'Lesson icon ' + (i + 1)); T(s14, ls[i][2], { x: 1.85, y: y + 0.12, w: 10.6, h: 0.45, fontSize: 20, bold: true, color: C.text2, fontFace: 'Cambria' }); T(s14, ls[i][3], { x: 1.85, y: y + 0.6, w: 10.6, h: 0.4, fontSize: 15, color: C.accent5 }); }

  // 12 closing dark
  const s15 = slide('DARK', 'Where it ended', 'What we learnt', 'All technical work is merged and signed off on 7 December 2026. The limits are about what was tested.');
  box(s15, 0.6, 1.7, 5.9, 4.0, C.text1, 'Limits card'); box(s15, 6.8, 1.7, 5.9, 4.0, C.accent1, 'Next card');
  T(s15, 'How far to trust this', { x: 0.95, y: 1.95, w: 5.2, h: 0.5, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.accent2 });
  T(s15, [{ text: 'One store, one month', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'One person wrote the questions and labels', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Two Claude models as test agents', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'The same not-recorded list in every format', options: { bullet: true } }], { x: 0.95, y: 2.65, w: 5.3, h: 3.0, fontSize: 17, color: C.background1 });
  T(s15, 'Done and next', { x: 7.15, y: 1.95, w: 5.2, h: 0.5, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.accent2 });
  T(s15, [{ text: 'Store 014 is signed off and merged', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Next: a blog post on the findings', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Then: the Oil & Gas benchmark', options: { bullet: true } }], { x: 7.15, y: 2.65, w: 5.3, h: 3.0, fontSize: 17, color: C.background1 });

  await pres.writeFile({ fileName: 'Store014-Ontology-Experiment-v3.pptx' });
  await applyTheme('Store014-Ontology-Experiment-v3.pptx', THEME);
  console.log('built');
})().catch(e => { console.error(e); process.exit(1); });
