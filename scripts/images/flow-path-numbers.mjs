// The numbers version of the path of one question, for post 220 (same-question-same-answer): the same steps as path.png, with how many of
// the 313 benchmark replies each layer gave, how many questions end at each step, and how the checkers judged those replies. Every number is read from
// src/data/plan-cache.json (built by refusal-bench/ontology/post_numbers.py); none is typed here. Saves public/images/same-question-same-answer/path-numbers.png.
// Run: node scripts/images/flow-path-numbers.mjs
import { chromium } from '@playwright/test';
import { mkdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const out = path.join(root, 'public', 'images', 'same-question-same-answer');
const pc = JSON.parse(readFileSync(path.join(root, 'src', 'data', 'plan-cache.json'), 'utf8'));
const S = pc.by_step, L = pc.layers, BL = pc.by_layer;
const RAMP = {
  teal: { fill: '#E1F5EE', stroke: '#0F6E56', title: '#085041', sub: '#0F6E56' },
  coral: { fill: '#FAECE7', stroke: '#993C1D', title: '#712B13', sub: '#993C1D' },
  gray: { fill: '#F1EFE8', stroke: '#5F5E5A', title: '#2C2C2A', sub: '#5F5E5A' },
  purple: { fill: '#EEEDFE', stroke: '#534AB7', title: '#3C3489', sub: '#534AB7' },
};
const F = 'font-family="Helvetica, Arial, sans-serif"';
let s = '';
const t = (x, y, txt, size, weight, fill, anchor = 'middle') =>
  (s += `<text ${F} x="${x}" y="${y}" text-anchor="${anchor}" dominant-baseline="central" font-size="${size}" font-weight="${weight}" fill="${fill}">${txt}</text>`);
// a box with a title, a subtitle and up to two lines of numbers
const box = (x, y, w, h, ramp, title, sub, nums = []) => {
  const c = RAMP[ramp];
  s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${c.fill}" stroke="${c.stroke}" stroke-width="1"/>`;
  const lines = [[title, 14, 700, c.title], ...(sub ? [[sub, 12, 400, c.sub]] : []), ...nums.map((n) => [n, 11.5, 700, c.title])];
  const gap = 17, top = y + h / 2 - ((lines.length - 1) * gap) / 2;
  lines.forEach(([txt, size, weight, fill], i) => t(x + w / 2, top + i * gap, txt, size, weight, fill));
};
const line = (x1, y1, x2, y2, dash = false) =>
  (s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#444441" stroke-width="${dash ? 1 : 1.5}" ${dash ? 'stroke-dasharray="4 4"' : ''} marker-end="url(#a)"/>`);
// how the checkers judged the replies that end at a step
const judged = (x) => {
  const out = [];
  const a = [x.correct && `${x.correct} right`, x.partly && `${x.partly} partly right`, x.wrong && `${x.wrong} wrong`].filter(Boolean);
  const r = [x.correct_refusal && `${x.correct_refusal} right refusal${x.correct_refusal === 1 ? '' : 's'}`, x.wrongly_refused && `${x.wrongly_refused} wrongly refused`].filter(Boolean);
  if (a.length) out.push(a.join(', '));
  if (r.length) out.push(r.join(', '));
  if (x.unverified) out.push(`${x.unverified} the checker could not decide`);
  return out;
};

const W = 910, LW = 300, X = 352, MW = 296, RX = 680, RW = 210, H0 = 40, P = 98, BH = 82;
const y = (i) => H0 + i * P;
t(20, 18, `The ${S.all.n} benchmark questions: the layer that gave each reply, where each ends, and how it was judged`, 14, 700, '#2C2C2A', 'start');

// left: the four layers, each with how many of the replies it gave and how they were judged. The ontology gives no reply of its own:
// it reads the words of the questions and holds the rules (calculations are BI work on the semantic layer)
s += `<rect x="20" y="${y(1)}" width="${LW}" height="${4 * 112 + 40}" rx="8" fill="none" stroke="#888780" stroke-width="1" stroke-dasharray="4 4"/>`;
t(32, y(1) + 18, 'Information layers: which gave each reply', 12, 400, '#5F5E5A', 'start');
[[`Data model · ${BL.data_model.n} replies`, `${L.tables} tables`, judged(BL.data_model)],
 [`Semantic layer and BI · ${BL.semantic.n} replies`, `${L.metrics} metrics, and calculations on them`,
  [`${BL.semantic_metric.n} from metrics, ${BL.semantic_calculation.n} calculations`, ...judged(BL.semantic)]],
 [`Ontology · no replies of its own`, `${L.concepts} concepts, ${L.rules} rules`,
  [`read the words of ${BL.ontology.read_through_ontology} questions`, 'gives meaning and rules, not numbers']],
 [`Knowledge layer · ${BL.knowledge.n} refusals`, `${L.kpis_with_blind_spots} KPIs, ${L.questions_records_cannot_answer} gaps`, judged(BL.knowledge)]]
  .forEach(([ti, sub, nums], i) => box(32, y(1) + 34 + i * 112, LW - 24, 100, 'gray', ti, sub, nums));

// middle: the steps, each with its count and how its replies were judged
const mid = [
  ['gray', `Business question`, `${S.all.n} benchmark questions`, []],
  ['teal', `Scope check · ${S['scope-check'].n}`, 'a store we hold?', judged(S['scope-check'])],
  ['teal', `Gap list + learned · ${S['gap-list'].n + S['knowledge-learned'].n}`, `${S['gap-list'].n} refused, ${S['knowledge-learned'].n} answered from checks`, judged(sumJ(S['gap-list'], S['knowledge-learned']))],
  ['teal', `Read the meaning · ${S.meaning.n}`, 'metric, product, dates', judged(S.meaning)],
  ['teal', `Resolver · ${S.resolver.n}`, 'else: ontology rules', judged(S.resolver)],
  ['teal', `Stored plan · ${S.cache.n}`, 'else: this exact wording', judged(S.cache)],
  ['teal', 'Run', 'fixed SQL, fixed row order', [[pc.now.identical_two_seeds ? 'same reply in two runs' : 'two runs differ', pc.now.identical_shuffled_rows ? 'and with rows shuffled' : 'but not with rows shuffled'].join(' ')]],
  ['teal', 'Write answer', 'from the meaning', []],
  ['gray', `All ${S.all.n} replies`, 'checked against the records', judged(S.all)],
];
mid.forEach(([r, ti, sub, nums], i) => { box(X, y(i), MW, BH, r, ti, sub, nums); if (i < mid.length - 1) line(X + MW / 2, y(i) + BH, X + MW / 2, y(i + 1) - 2); });

// the two knowledge-layer steps counted together
function sumJ(a, b) { const o = {}; for (const k of ['n', 'answered', 'refused', 'correct', 'partly', 'wrong', 'correct_refusal', 'wrongly_refused', 'unverified']) o[k] = a[k] + b[k]; return o; }

// the layers are read at these steps (dashed)
const mids = [2, 3, 4, 6].map((i) => y(i) + BH / 2);
s += `<path d="M${20 + LW} ${y(3) + BH / 2} L${20 + LW + 16} ${y(3) + BH / 2} M${20 + LW + 16} ${mids[0]} L${20 + LW + 16} ${mids[3]}" fill="none" stroke="#888780" stroke-width="1" stroke-dasharray="4 4"/>`;
mids.forEach((v) => line(20 + LW + 16, v, X - 2, v, true));

// right: the refusals, and the offline path a plan takes: a model drafts it, code checks it, a person reviews it
box(RX, y(1), RW, y(2) + BH - y(1), 'gray', 'Polite refusal', 'names the gap', [`${S['scope-check'].n + S['gap-list'].n} of ${S.all.n} stop here`]);
line(X + MW, y(1) + BH / 2, RX - 2, y(1) + BH / 2); line(X + MW, y(2) + BH / 2, RX - 2, y(2) + BH / 2);
box(RX, y(3), RW, BH, 'coral', 'Model drafts plans', 'offline only', ['drafted the stored plans']);
box(RX, y(4), RW, BH, 'teal', 'Code checks them', 'stored if they pass', [`${pc.plan_cache.stored_plans} stored`]);
box(RX, y(5), RW, BH, 'purple', 'Person reviews', 'approves before use', [`${pc.plan_cache.reviewed_by_a_person} of ${pc.plan_cache.stored_plans} reviewed so far`]);
line(RX + RW / 2, y(3) + BH, RX + RW / 2, y(4) - 2); line(RX + RW / 2, y(4) + BH, RX + RW / 2, y(5) - 2);
line(RX, y(5) + 30, X + MW + 2, y(5) + 30);
box(RX, y(6), RW, BH, 'gray', 'Polite refusal', 'says what is missing', [`${S.refused.n} of ${S.all.n} end here`]);
s += `<path d="M${X + MW} ${y(5) + 62} L${X + MW + 14} ${y(5) + 62} L${X + MW + 14} ${y(6) + BH / 2} L${RX - 2} ${y(6) + BH / 2}" fill="none" stroke="#444441" stroke-width="1.5" marker-end="url(#a)"/>`;

// legend
const HH = y(8) + BH + 60;
[[60, 'teal', 'code decides'], [220, 'coral', 'model drafts plans, offline only'], [480, 'purple', 'a person decides'], [660, 'gray', 'start, end, refusal']].forEach(([x, r, txt]) => {
  s += `<rect x="${x}" y="${HH - 37}" width="14" height="14" rx="3" fill="${RAMP[r].fill}" stroke="${RAMP[r].stroke}" stroke-width="1"/>`;
  t(x + 22, HH - 30, txt, 12, 400, '#444441', 'start');
});

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${HH}" viewBox="0 0 ${W} ${HH}"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs><rect width="${W}" height="${HH}" fill="#FBFBF7"/>${s}</svg>`;
mkdirSync(out, { recursive: true });
const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
const page = await browser.newPage({ viewport: { width: W, height: HH }, deviceScaleFactor: 2 });
await page.setContent(`<body style="margin:0">${svg}</body>`);
// fail if any text runs past its box (296, 210 or 276 px wide, less padding)
const wide = await page.evaluate(([mx, rx, lx]) => [...document.querySelectorAll('text[text-anchor="middle"]')].map((e) => {
  const x = +e.getAttribute('x'), w = e.getBBox().width;
  const room = Math.abs(x - mx) < 2 ? 280 : Math.abs(x - rx) < 2 ? 196 : Math.abs(x - lx) < 2 ? 262 : 9999;
  return [e.textContent, Math.round(w), room];
}).filter(([, w, room]) => w > room), [X + MW / 2, RX + RW / 2, 32 + (LW - 24) / 2]);
const head = await page.evaluate((w) => [...document.querySelectorAll('text[text-anchor="start"]')].filter((e) => +e.getAttribute('x') === 20 && e.getBBox().width > w - 40).map((e) => e.textContent), W);
wide.push(...head.map((h) => [h, 'heading', W - 40]));
if (wide.length) { console.error('text too wide:', wide); process.exit(1); }
await page.screenshot({ path: path.join(out, 'path-numbers.png') });
await browser.close();
console.log('wrote', path.join(out, 'path-numbers.png'), W, HH);
