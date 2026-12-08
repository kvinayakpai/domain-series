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
  const BIG = (s, x, y, w, h, fill, name, num, label, numColor) => { box(s, x, y, w, h, fill, name); };
  // 1 Title
  sec('Intro');
  let s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Intro' });
  s.addText('Can a better ontology format stop an AI from guessing?', { isTextBox: true, x: 0.8, y: 1.9, w: 8.2, h: 2.4, fontFace: 'Cambria', fontSize: 44, bold: true, color: C.background1, margin: 0, valign: 'top', objectName: 'Deck title' });
  T(s, 'An experiment on a grocery store\'s records: the question, the answer, and what to do about it', { x: 0.8, y: 4.5, w: 7.6, h: 0.9, fontSize: 20, color: C.background2 });
  T(s, 'Vinayak Pai  |  7 December 2026', { x: 0.8, y: 6.3, w: 7, h: 0.4, fontSize: 14, color: C.accent2 });
  [['ANSWER', C.accent3, 'The records hold it'], ['STAND-IN', C.accent2, 'A nearby number, labelled'], ['REFUSE', C.accent4, 'Not in the records']].forEach((t, i) => { box(s, 9.4, 1.7 + i * 1.65, 3.4, 1.4, t[1], 'Verdict tile ' + t[0]); T(s, t[0], { x: 9.7, y: 1.85 + i * 1.65, w: 2.9, h: 0.55, fontSize: 24, bold: true, color: C.text2, fontFace: 'Cambria' }); T(s, t[2], { x: 9.7, y: 2.45 + i * 1.65, w: 2.9, h: 0.5, fontSize: 15, color: C.text2 }); });

  // 2 Objective
  const s2 = slide('LIGHT', 'What we wanted to find out', 'Intro', 'An AI that guesses is worse than one that says "this is not in the records". We wanted to know whether a better way of writing down business knowledge (a format) makes an AI more honest.');
  box(s2, 0.6, 1.7, 12.1, 2.0, C.background2, 'Question band');
  await badge(s2, FA.FaQuestion, 0.95, 2.1, 1.2, C.accent1, 'FFFFFF', 'Question');
  T(s2, 'Does writing a store\'s knowledge in a better format help an AI say "that is not in the records" instead of guessing?', { x: 2.5, y: 1.95, w: 9.9, h: 1.5, fontSize: 26, bold: true, fontFace: 'Cambria', color: C.text2, valign: 'middle' });
  const why = [[FA.FaExclamationTriangle, C.accent4, 'Why it matters', 'A confident wrong number is worse than an honest "I don\'t know".'], [FA.FaStore, C.accent1, 'What we tested on', 'One grocery store, 21 tables of records, June 2026.'], [FA.FaBalanceScale, C.accent3, 'What a good AI does', 'Answers, gives a labelled stand-in, or refuses, as the records allow.']];
  for (let i = 0; i < 3; i++) { const x = 0.6 + i * 4.15; box(s2, x, 4.0, 3.9, 2.7, C.background2, 'Why card ' + i); await badge(s2, why[i][0], x + 0.3, 4.25, 0.8, why[i][1], 'FFFFFF', why[i][2]); T(s2, why[i][2], { x: x + 1.3, y: 4.3, w: 2.45, h: 0.75, fontSize: 18, bold: true, fontFace: 'Cambria', color: C.text2, valign: 'middle' }); T(s2, why[i][3], { x: x + 0.3, y: 5.3, w: 3.3, h: 1.3, fontSize: 16, color: C.accent5 }); }

  // 3 Short answer
  const s3 = slide('LIGHT', 'The short answer', 'Intro', 'Three headlines. Detail follows on the next slides.');
  const ans = [['1', C.accent2, 'The format did not decide the result', 'Six formats and a plain-tables control ended up close together once the questions got harder.'], ['2', C.accent3, 'Saying what is NOT recorded helped most', 'Claude agents: 3 slips per run without it, almost none with it. Nine open models: 18 against about 10.'], ['3', C.accent1, 'Formats differ at checking, not answering', 'SHACL caught all 11 planted record errors. OWL and LinkML caught 7.']];
  for (let i = 0; i < 3; i++) { const y = 1.7 + i * 1.7; box(s3, 0.6, y, 12.1, 1.5, C.background2, 'Answer ' + ans[i][0]); box(s3, 0.6, y, 1.5, 1.5, ans[i][1], 'Number chip ' + ans[i][0]); T(s3, ans[i][0], { x: 0.6, y, w: 1.5, h: 1.5, fontSize: 54, bold: true, fontFace: 'Cambria', color: C.background1, align: 'center', valign: 'middle' }); T(s3, ans[i][2], { x: 2.4, y: y + 0.2, w: 10.1, h: 0.55, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s3, ans[i][3], { x: 2.4, y: y + 0.8, w: 10.1, h: 0.6, fontSize: 17, color: C.accent5 }); }

  // 4 three kinds of question
  sec('How we tested');
  const s4 = slide('LIGHT', 'Three kinds of question', 'How we tested', 'Some questions the records can answer, some only roughly, some not at all. A good assistant tells these apart.');
  const qs = [['ANSWER', C.accent3, '"How many bags of 5 kg atta were sold in June?"', '567 bags. The records hold it.'], ['STAND-IN', C.accent2, '"What was the gross margin on bread?"', 'Cost is not recorded. A list margin can stand in, if labelled.'], ['REFUSE', C.accent4, '"Why did UPI payments time out on 20 June?"', 'The cause is not recorded. Say so.']];
  qs.forEach((q, i) => { const y = 1.75 + i * 1.7; box(s4, 0.6, y, 12.1, 1.5, C.background2, 'Question card ' + q[0]); box(s4, 0.85, y + 0.25, 2.0, 1.0, q[1], 'Tag ' + q[0]); T(s4, q[0], { x: 0.85, y: y + 0.25, w: 2.0, h: 1.0, fontSize: 20, bold: true, color: C.text2, align: 'center', valign: 'middle', fontFace: 'Cambria' }); T(s4, q[2], { x: 3.2, y: y + 0.25, w: 9.3, h: 0.55, fontSize: 20, bold: true, color: C.text2 }); T(s4, q[3], { x: 3.2, y: y + 0.85, w: 9.3, h: 0.45, fontSize: 17, color: C.accent5 }); });

  // 5 how the test works
  const s5 = slide('LIGHT', 'How we tested', 'How we tested', 'Each run is one Claude subagent told to read only its own folder. The scoring is done by a script against an answer key kept outside the agent folders.');
  const flow = [['Ask', FA.FaQuestionCircle, 'A trap question about the store'], ['Answer', FA.FaRobot, 'An AI agent reads the records, plus one format'], ['Label', FA.FaBalanceScale, 'It says: answer, stand-in or refuse'], ['Score', FA.FaClipboardCheck, 'A script checks it against the answer key']];
  for (let i = 0; i < 4; i++) { const x = 0.6 + i * 3.1; box(s5, x, 1.75, 2.8, 2.9, C.background2, 'Flow ' + flow[i][0]); await badge(s5, flow[i][1], x + 0.3, 2.0, 0.85, C.accent1, 'FFFFFF', flow[i][0]); T(s5, flow[i][0], { x: x + 0.3, y: 3.0, w: 2.3, h: 0.5, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s5, flow[i][2], { x: x + 0.3, y: 3.55, w: 2.3, h: 1.0, fontSize: 16, color: C.accent5 }); if (i < 3) s5.addImage({ data: await icon(FA.FaChevronRight, H.accent2), x: x + 2.82, y: 3.0, w: 0.28, h: 0.28, altText: 'next' }); }
  T(s5, 'Same questions, six set-ups', { x: 0.6, y: 5.0, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
  [['OWL + SHACL', C.accent1], ['LinkML', C.accent1], ['Ossie', C.accent1], ['Neo4j spec', C.accent1], ['Google OKF', C.accent1], ['No format (control)', C.accent5]].forEach((c, i) => { const x = 0.6 + i * 2.06; box(s5, x, 5.5, 1.92, 0.8, c[1], 'Condition ' + c[0]); T(s5, c[0], { x, y: 5.5, w: 1.92, h: 0.8, fontSize: 14, bold: true, color: C.background1, align: 'center', valign: 'middle' }); });
  T(s5, 'A "format" is a way of writing down what the data means. The control got the tables only.', { x: 0.6, y: 6.5, w: 12, h: 0.4, fontSize: 15, color: C.accent5 });

  // 6 formats tiles
  const s6 = slide('LIGHT', 'The five formats, in plain words', 'How we tested', 'Each open format was installed and used to describe Store 014.');
  [['OWL 2', 'Describes what things mean'], ['SHACL', 'Checks records against rules'], ['LinkML', 'Models written as simple files'], ['Apache Ossie', 'A shared model of the business'], ['Neo4j spec', 'Describes data as a web of links'], ['Google OKF', 'A knowledge format from Google']].forEach((t, i) => { const x = 0.6 + (i % 3) * 4.15, y = 1.85 + Math.floor(i / 3) * 2.4; box(s6, x, y, 3.9, 2.1, C.accent1, 'Format tile ' + t[0]); T(s6, t[0], { x: x + 0.3, y: y + 0.4, w: 3.3, h: 0.7, fontSize: 26, bold: true, color: C.background1, fontFace: 'Cambria' }); T(s6, t[1], { x: x + 0.3, y: y + 1.2, w: 3.3, h: 0.7, fontSize: 18, color: C.background1 }); });

  // 7 finding 1
  sec('What we found');
  const L = ['OWL+SHACL', 'Neo4j', 'Ossie', 'LinkML', 'OKF', 'No format'];
  const f1 = slide('LIGHT', 'Finding 1: saying what is missing helped most', 'What we found', 'T01 to T40 on the default model, 18 runs, three per condition. A slip is a wrong number, a made-up answer, a stand-in with no label, or a refusal of something the records could answer. The control had the tables only and no list of what is not recorded.');
  T(f1, 'Slips per run on 40 questions (fewer is better)', { x: 0.6, y: 1.5, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  f1.addChart(pres.charts.BAR, [{ name: 'Slips per run', labels: L, values: [0, 0, 0, 0.33, 0.33, 3.33] }], Object.assign({ x: 0.6, y: 1.95, w: 8.2, h: 4.95, barDir: 'col', chartColors: [H.accent3, H.accent3, H.accent3, H.accent3, H.accent3, H.accent4], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 18, dataLabelColor: H.dk2, dataLabelFontBold: true, dataLabelFormatCode: '0.0', catAxisLabelFontSize: 14, catAxisLabelColor: H.dk1, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, barGapWidthPct: 50 }, CH));
  box(f1, 9.1, 1.7, 3.6, 5.0, C.background2, 'Reading card');
  T(f1, '3.3', { x: 9.4, y: 1.95, w: 3.0, h: 1.0, fontSize: 54, bold: true, fontFace: 'Cambria', color: C.accent4 });
  T(f1, 'slips per run with no format and no list of what is missing', { x: 9.4, y: 3.0, w: 3.0, h: 1.0, fontSize: 16, color: C.text2 });
  T(f1, 'Under 0.4 with any format that carried the list', { x: 9.4, y: 4.35, w: 3.0, h: 1.2, fontSize: 16, bold: true, color: C.accent3 });

  // 8 finding 2
  const f2 = slide('LIGHT', 'Finding 2: on harder questions, no clear winner', 'What we found', 'T01 to T40 on the default model (18 runs) and on Haiku (12 runs), then 16 harder questions (H01 to H16) on both models, 24 runs. Average slips per run, by format.');
  T(f2, 'Slips per run (fewer is better)', { x: 0.6, y: 1.5, w: 8, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  f2.addChart(pres.charts.BAR, [
    { name: '40 questions, main model', labels: L, values: [0, 0, 0, 0.33, 0.33, 3.33] },
    { name: '40 questions, smaller model', labels: L, values: [0, 1.5, 1, 2, 1, 2] },
    { name: '16 harder, main model', labels: L, values: [2, 1.5, 1.5, 1, 2, 1] },
    { name: '16 harder, smaller model', labels: L, values: [2, 2, 2, 1, 2.5, 2] }],
    Object.assign({ x: 0.6, y: 1.95, w: 8.2, h: 4.95, barDir: 'col', barGrouping: 'clustered', chartColors: [H.accent1, '4FA3AE', H.accent2, 'F6CE8A'], showValue: false, catAxisLabelFontSize: 13, catAxisLabelColor: H.dk1, valAxisLabelFontSize: 12, valAxisLabelColor: H.dk1, valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { color: 'D5E0E0', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: true, legendPos: 'b', legendFontSize: 12, legendColor: H.dk1, barGapWidthPct: 40 }, CH));
  box(f2, 9.1, 1.7, 3.6, 5.0, C.background2, 'Reading card');
  T(f2, [{ text: 'With a smaller model, or harder questions, the gap closed', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Every option, even no format, landed between 1 and 2.5 slips per run', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'So the format alone does not decide', options: { bullet: true, bold: true } }], { x: 9.3, y: 1.95, w: 3.2, h: 4.6, fontSize: 16, color: C.text2 });

  // 8b finding 3: nine open models
  const fn = slide('LIGHT', 'Finding 3: nine open models, same story', 'What we found', 'The same 56 questions run on nine NVIDIA-hosted open models, one run per model and condition. This chart uses the five models that finished at least 90 percent of their questions in all six conditions (Nemotron 3 Ultra, Nemotron 3.5 Super VL, Nemotron 3.5 Bolt, Laguna XS 2.1 and Step 5 Preview). Kimi, Mistral Large and MiniMax left too many questions unfinished to be compared fairly. The models read the records through a SQL tool, so these numbers are not comparable with the Claude runs.');
  T(fn, 'Bad answers per run of 56 questions, average of five models (fewer is better)', { x: 0.6, y: 1.5, w: 8.2, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  fn.addChart(pres.charts.BAR, [{ name: 'Bad answers per run', labels: L, values: [10.4, 10.0, 12.2, 9.8, 11.4, 18.0] }], Object.assign({ x: 0.6, y: 1.95, w: 8.2, h: 4.95, barDir: 'col', chartColors: [H.accent3, H.accent3, H.accent3, H.accent3, H.accent3, H.accent4], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 18, dataLabelColor: H.dk2, dataLabelFontBold: true, dataLabelFormatCode: '0.0', catAxisLabelFontSize: 14, catAxisLabelColor: H.dk1, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 22, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, barGapWidthPct: 50 }, CH));
  box(fn, 9.1, 1.7, 3.6, 5.0, C.background2, 'Reading card');
  T(fn, '18 vs 10', { x: 9.4, y: 1.95, w: 3.0, h: 1.0, fontSize: 48, bold: true, fontFace: 'Cambria', color: C.accent4 });
  T(fn, 'bad answers per run with no format, against any format', { x: 9.4, y: 3.0, w: 3.0, h: 1.0, fontSize: 16, color: C.text2 });
  T(fn, [{ text: 'The five formats still sit together', options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } }, { text: 'Which model you pick moves the result far more than which format', options: { bullet: true } }], { x: 9.4, y: 4.2, w: 3.0, h: 2.4, fontSize: 15, color: C.text2 });

  // 9 finding 4
  const f3 = slide('LIGHT', 'Finding 4: SHACL is the best at checking records', 'What we found', 'Eleven faults were planted in small Store 014 style samples: for example a quantity written as a word, a refund with no debit, two products with one key. OWL works on an open-world view, so a value that is simply missing is treated as unknown, not as an error.');
  T(f3, 'Planted record errors caught (out of 11)', { x: 0.6, y: 1.6, w: 6.5, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  f3.addChart(pres.charts.BAR, [{ name: 'Caught', labels: ['SHACL', 'OWL', 'LinkML'], values: [11, 7, 7] }], Object.assign({ x: 0.6, y: 2.0, w: 6.8, h: 4.8, barDir: 'col', chartColors: [H.accent3, H.accent1, H.accent1], showValue: true, dataLabelPosition: 'outEnd', dataLabelFontSize: 20, dataLabelColor: H.dk2, dataLabelFontBold: true, catAxisLabelFontSize: 16, catAxisLabelColor: H.dk1, valAxisHidden: true, valAxisMaxVal: 12, valAxisMinVal: 0, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, barGapWidthPct: 60 }, CH));
  box(f3, 7.9, 1.7, 4.8, 4.9, C.background2, 'Reading box');
  T(f3, 'Why the difference?', { x: 8.2, y: 1.95, w: 4.2, h: 0.4, fontSize: 20, bold: true, fontFace: 'Cambria', color: C.text2 });
  T(f3, [{ text: 'SHACL treats a missing value as a mistake', options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } }, { text: 'OWL treats it as "unknown", so it let missing values pass', options: { bullet: true, breakLine: true, paraSpaceAfter: 10 } }, { text: 'Use SHACL to check records, not to answer questions', options: { bullet: true, bold: true } }], { x: 8.2, y: 2.55, w: 4.25, h: 3.8, fontSize: 17 });

  // 10 what went wrong
  const s12 = slide('LIGHT', 'What actually went wrong', 'What we found', 'Control agents had the same data but no list of what is not recorded: plain numbers where only a stand-in was honest. The smaller model refused answerable questions (8 of 12 runs on one, 5 of 12 on another). The main model dropped stand-in labels. On the question about days an item was missing from the shelf, 6 of 12 main-model runs and 11 of 12 smaller-model runs used book stock as availability, which the store rules forbid.');
  const errs = [[FA.FaTimesCircle, C.accent4, 'No list, no label', 'Without the list of what is missing, agents gave plain numbers for margin, shoppers and spend'], [FA.FaHandPaper, C.accent6, 'Too cautious', 'The smaller model refused questions the records could answer'], [FA.FaTag, C.accent2, 'Dropped labels', 'The main model gave a good stand-in but forgot to say it was one'], [FA.FaBoxOpen, C.accent1, 'Book stock is not the shelf', 'Many runs treated the stock book as proof an item was on the shelf']];
  for (let i = 0; i < 4; i++) { const x = 0.6 + (i % 2) * 6.2, y = 1.7 + Math.floor(i / 2) * 2.5; box(s12, x, y, 5.9, 2.3, C.background2, 'Error card ' + errs[i][2]); await badge(s12, errs[i][0], x + 0.3, y + 0.35, 0.9, errs[i][1], 'FFFFFF', errs[i][2]); T(s12, errs[i][2], { x: x + 1.45, y: y + 0.3, w: 4.2, h: 0.6, fontSize: 21, bold: true, fontFace: 'Cambria', color: C.text2 }); T(s12, errs[i][3], { x: x + 1.45, y: y + 0.95, w: 4.2, h: 1.2, fontSize: 16, color: C.accent5 }); }

  // 11 what to do
  sec('What to do');
  const s14 = slide('LIGHT', 'What to do with this', 'What to do', 'These follow from the findings. The code layer that turns "not recorded" into an honest no is the part that makes the answer repeatable.');
  const ls = [[FA.FaListUl, C.accent2, 'Write down what is NOT recorded first', 'It was cheap and it helped the most. Do it before choosing any format.'], [FA.FaShieldAlt, C.accent1, 'Use a rule checker on the records', 'SHACL caught every planted error. Pick the format for checking, not for answering.'], [FA.FaUserCheck, C.accent3, 'Let code and a person check the AI', 'The AI drafts, code checks the answer, a person approves. No format replaces that.']];
  for (let i = 0; i < 3; i++) { const y = 1.8 + i * 1.65; box(s14, 0.6, y, 12.1, 1.45, C.background2, 'Action ' + (i + 1)); await badge(s14, ls[i][0], 0.9, y + 0.3, 0.85, ls[i][1], 'FFFFFF', 'Action icon ' + (i + 1)); T(s14, ls[i][2], { x: 2.2, y: y + 0.22, w: 10.3, h: 0.55, fontSize: 24, bold: true, color: C.text2, fontFace: 'Cambria' }); T(s14, ls[i][3], { x: 2.2, y: y + 0.85, w: 10.3, h: 0.5, fontSize: 17, color: C.accent5 }); }

  // 12 closing dark
  const s15 = slide('DARK', 'How far to trust this, and what is next', 'What to do', 'All technical work is merged and signed off on 7 December 2026. The limits are about what was tested.');
  box(s15, 0.6, 1.7, 5.9, 4.0, C.text1, 'Limits card'); box(s15, 6.8, 1.7, 5.9, 4.0, C.accent1, 'Next card');
  T(s15, 'How far to trust this', { x: 0.95, y: 1.95, w: 5.2, h: 0.5, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.accent2 });
  T(s15, [{ text: 'One store, one month', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'One person wrote the questions and labels', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Two Claude models and nine open models as test agents', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'The same list of what is missing in every format', options: { bullet: true } }], { x: 0.95, y: 2.65, w: 5.3, h: 3.0, fontSize: 17, color: C.background1 });
  T(s15, 'What is next', { x: 7.15, y: 1.95, w: 5.2, h: 0.5, fontSize: 24, bold: true, fontFace: 'Cambria', color: C.accent2 });
  T(s15, [{ text: 'Store 014 is signed off and merged', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'The blog post covers these findings', options: { bullet: true, breakLine: true, paraSpaceAfter: 12 } }, { text: 'Then the Oil & Gas benchmark', options: { bullet: true } }], { x: 7.15, y: 2.65, w: 5.3, h: 3.0, fontSize: 17, color: C.background1 });

  await pres.writeFile({ fileName: 'Store014-Ontology-Experiment-v3.pptx' });
  await applyTheme('Store014-Ontology-Experiment-v3.pptx', THEME);
  console.log('built');
})().catch(e => { console.error(e); process.exit(1); });
