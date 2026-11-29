// The path of one question for post 220 (same-question-same-answer): the four layers on the left, the steps down the middle (the first
// that applies answers), the two refusal exits, and the offline path of a plan: a model drafts it, code checks it, a person reviews it. Draws an SVG and saves it as public/images/same-question-same-answer/path.png.
// Run: node scripts/images/flow-path.mjs
import { chromium } from '@playwright/test';
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const out = path.join(root, 'public', 'images', 'same-question-same-answer');
const RAMP = {
  teal: { fill: '#E1F5EE', stroke: '#0F6E56', title: '#085041', sub: '#0F6E56' },
  coral: { fill: '#FAECE7', stroke: '#993C1D', title: '#712B13', sub: '#993C1D' },
  gray: { fill: '#F1EFE8', stroke: '#5F5E5A', title: '#2C2C2A', sub: '#5F5E5A' },
  purple: { fill: '#EEEDFE', stroke: '#534AB7', title: '#3C3489', sub: '#534AB7' },
};
const F = "font-family=\"Helvetica, Arial, sans-serif\"";
let s = '';
const box = (x, y, w, h, ramp, title, sub) => {
  const c = RAMP[ramp];
  s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${c.fill}" stroke="${c.stroke}" stroke-width="1"/>`;
  const cx = x + w / 2;
  if (sub === undefined) s += `<text ${F} x="${cx}" y="${y + h / 2}" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="700" fill="${c.title}">${title}</text>`;
  else {
    const top = y + h / 2 - (h > 100 ? 10 : sub ? 9 : 0);
    s += `<text ${F} x="${cx}" y="${top}" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="700" fill="${c.title}">${title}</text>`;
    s += `<text ${F} x="${cx}" y="${top + 19}" text-anchor="middle" dominant-baseline="central" font-size="12" fill="${c.sub}">${sub}</text>`;
  }
};
const line = (x1, y1, x2, y2, dash = false) => (s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#444441" stroke-width="1.5" ${dash ? 'stroke-dasharray="4 4" stroke-width="1"' : ''} marker-end="url(#a)"/>`);

// left: the four layers
s += `<rect x="30" y="110" width="225" height="330" rx="8" fill="none" stroke="#888780" stroke-width="1" stroke-dasharray="4 4"/>`;
s += `<text ${F} x="42" y="130" font-size="12" fill="#5F5E5A">Information layers, read only</text>`;
[['Data model', 'what is recorded'], ['Semantic layer', 'KPIs and metrics'], ['Ontology', 'concepts, links, rules'], ['Knowledge layer', 'blind spots, gaps']].forEach(([t, sub], i) => box(42, 144 + i * 70, 201, 56, 'gray', t, sub));

// middle: the question, the checks, the three ways to answer (the first that applies), run, write, answer
const mid = [
  ['gray', 'Business question', undefined], ['teal', 'Scope check', 'a store we hold?'], ['teal', 'Gap list', 'known blind spots'],
  ['teal', 'Read the meaning', 'metric, product, dates'], ['teal', 'Resolver', 'else: ontology rules'], ['teal', 'Stored plan', 'else: this exact wording'],
  ['teal', 'Run', 'fixed SQL, fixed row order'], ['teal', 'Write answer', 'from the meaning'], ['gray', 'Answer', 'with the layers it used'],
];
mid.forEach(([r, t, sub], i) => { box(280, 40 + i * 70, 180, 50, r, t, sub); if (i < mid.length - 1) line(370, 90 + i * 70, 370, 108 + i * 70); });

// layers are read at these steps (dashed)
s += `<path d="M255 275 L268 275 M268 205 L268 485" fill="none" stroke="#888780" stroke-width="1" stroke-dasharray="4 4"/>`;
[205, 275, 345, 485].forEach((y) => line(268, y, 278, y, true));

// right: refusals, and the offline path a plan takes before it is stored: a model drafts it, code checks it, a person reviews it
box(490, 110, 150, 120, 'gray', 'Polite refusal', 'names the gap');
line(460, 135, 488, 135); line(460, 205, 488, 205);
box(490, 250, 150, 50, 'coral', 'Model drafts plans', 'offline only');
box(490, 320, 150, 50, 'teal', 'Code checks them', 'stored if they pass');
box(490, 390, 150, 50, 'purple', 'Person reviews', 'approves before use');
line(565, 300, 565, 318); line(565, 370, 565, 388);
line(490, 415, 462, 415);
box(490, 460, 150, 50, 'gray', 'Polite refusal', 'says what is missing');
s += `<path d="M460 432 L475 432 L475 485 L488 485" fill="none" stroke="#444441" stroke-width="1.5" marker-end="url(#a)"/>`;

// legend
const key = [[40, 'teal', 'code decides'], [150, 'coral', 'model drafts plans, offline only'], [362, 'purple', 'a person decides'], [500, 'gray', 'start, end, refusal']];
key.forEach(([x, r, t]) => {
  s += `<rect x="${x}" y="683" width="14" height="14" rx="3" fill="${RAMP[r].fill}" stroke="${RAMP[r].stroke}" stroke-width="1"/><text ${F} x="${x + 22}" y="691" dominant-baseline="central" font-size="12" fill="#444441">${t}</text>`;
});

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="680" height="730" viewBox="0 0 680 730"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs><rect width="680" height="730" fill="#FBFBF7"/>${s}</svg>`;
mkdirSync(out, { recursive: true });
writeFileSync(path.join(out, 'path.svg'), svg);
const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
const page = await browser.newPage({ viewport: { width: 680, height: 730 }, deviceScaleFactor: 2 });
await page.setContent(`<body style="margin:0">${svg}</body>`);
await page.screenshot({ path: path.join(out, 'path.png') });
await browser.close();
console.log('wrote', path.join(out, 'path.png'));
