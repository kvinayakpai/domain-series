// Renders the 1200x630 link-preview images into public/og/ with the site's fonts.
// Run after changing a post's title, record or reality line, or the description of a post without
// them: npm run og (or npm run og -- <name> ... for some)
import { chromium } from '@playwright/test';
import { readFileSync, readdirSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// Fonts are inlined as data URIs: a page created with setContent cannot load file:// fonts.
const font = (p) => `data:font/woff2;base64,${readFileSync(path.join(root, 'node_modules', p)).toString('base64')}`;
const outDir = path.join(root, 'public', 'og');
mkdirSync(outDir, { recursive: true });

const fontCss = `
@font-face { font-family: Anek; font-weight: 100 800; font-stretch: 75% 125%;
  src: url(${font('@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2')}) format('woff2'); }
@font-face { font-family: Anek; font-weight: 100 800; font-stretch: 75% 125%; unicode-range: U+0100-024F, U+20A0-20C0;
  src: url(${font('@fontsource-variable/anek-latin/files/anek-latin-latin-ext-standard-normal.woff2')}) format('woff2'); }
@font-face { font-family: Literata; font-weight: 200 900;
  src: url(${font('@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2')}) format('woff2'); }
@font-face { font-family: Literata; font-weight: 200 900; unicode-range: U+0100-024F, U+20A0-20C0;
  src: url(${font('@fontsource-variable/literata/files/literata-latin-ext-opsz-normal.woff2')}) format('woff2'); }
@font-face { font-family: PlexMono; font-weight: 400;
  src: url(${font('@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2')}) format('woff2'); }
@font-face { font-family: PlexMono; font-weight: 400; unicode-range: U+0100-024F, U+20A0-20C0;
  src: url(${font('@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-ext-400-normal.woff2')}) format('woff2'); }
`;

const esc = (s = '') => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

function readPosts() {
  const dir = path.join(root, 'src', 'content', 'posts');
  return readdirSync(dir).filter((f) => /\.mdx?$/.test(f)).map((f) => {
    const fm = readFileSync(path.join(dir, f), 'utf8').split('---')[1];
    const get = (k) => (fm.match(new RegExp(`^${k}:\\s*"(.*)"\\s*$`, 'm')) || [])[1];
    // A post names its part beside the series; the opener speaks for the whole series.
    const part = {
      shelf: 'the shelf', truck: 'the truck', money: 'the money', together: 'linking the KPIs', practice: 'for practitioners',
      'on-start': 'season two · ontology', 'on-detour': 'ontology · a technical detour', 'on-retail': 'ontology · retail', 'on-logistics': 'ontology · logistics', 'on-payments': 'ontology · payments', 'on-recap': 'ontology · the whole map', 'on-together': 'ontology · putting it together',
      'og-start': 'oil & gas', well: 'oil & gas · the well', pipe: 'oil & gas · the pipe & ship', refinery: 'oil & gas · the refinery', 'og-together': 'oil & gas · linking the KPIs',
    }[get('part')];
    // A post without a record and reality line (Season 2's opening posts) shows its description.
    return { name: get('slug'), title: get('title'), record: get('record'), reality: get('reality'), lede: get('description'), domain: get('domain') ?? part };
  });
}

const cards = [
  { name: 'home', title: 'Why domain matters', lede: 'Every KPI is computed from a record, and every record has a blind spot. In the agentic era, domain knowledge is what knows it.' },
  { name: 'kpis', title: 'Domain KPIs, x-rayed', lede: 'Eighteen retail, logistics and payments KPIs, one per post, each measured twice: as the systems report it, and as it really was.' },
  { name: 'demo', title: 'One grocery basket, three domains', lede: 'A supermarket in Bengaluru, its warehouse and its milk route. Synthetic, seeded, and the same for every reader.' },
  { name: 'kit', title: 'Take it to work', lede: 'A benchmark with an answer key, domain tests in dbt, and a domain layer for your agents. All on one synthetic store.' },
  { name: 'ontology', title: 'Ontology is all about domain knowledge', domain: 'season two', lede: 'What an ontology is, why AI agents need one, and how one ontology solves every Season 1 problem at Store 014.' },
  { name: 'oil-and-gas', title: 'Oil & Gas', domain: 'season three', lede: 'Eighteen KPIs from a simulated oil field and refinery in March 2026, one per post, each measured twice: as the records report it, and as it really was.' },
  ...readPosts(),
];

function html(c) {
  const body = c.record
    ? `<dl>
         <dt>The record says</dt><dd class="rec">${esc(c.record)}</dd>
         <dt>What actually happened</dt><dd class="real"><span>${esc(c.reality)}</span></dd>
       </dl>`
    : `<p class="lede">${esc(c.lede)}</p>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    ${fontCss}
    * { box-sizing: border-box; margin: 0; }
    html, body { width: 1200px; height: 630px; }
    body { background: #f5f6f4; color: #1b2430; font-family: Literata, serif; padding: 64px 72px; display: flex; flex-direction: column; }
    .series { font-family: Anek; font-weight: 700; font-stretch: 75%; font-size: 30px; }
    h1 { font-family: Anek; font-weight: 660; font-stretch: 78%; font-size: 92px; line-height: 0.98; margin-top: 28px; letter-spacing: -0.01em; }
    dl { margin-top: 36px; display: grid; gap: 6px; }
    dt { font-family: Anek; font-size: 24px; color: #59626d; font-weight: 500; }
    dd { margin-bottom: 14px; }
    .rec { font-family: PlexMono; color: #2f55a4; font-size: 34px; letter-spacing: -0.01em; }
    .real span { font-size: 40px; line-height: 1.3; background: #ffe14d; padding: 0 8px; box-decoration-break: clone; }
    .lede { font-size: 38px; line-height: 1.35; margin-top: 30px; max-width: 980px; }
    .url { margin-top: auto; font-family: Anek; font-size: 24px; color: #59626d; }
  </style></head><body>
    ${c.name === 'home' ? '' : `<div class="series">Why Domain Matters${c.domain ? `: ${esc(c.domain.toLowerCase())}` : ''}</div>`}
    <h1 style="font-size:${c.title.length > 60 ? 64 : c.title.length > 40 ? 76 : 92}px">${esc(c.title)}</h1>
    ${body}
    <div class="url">kvinayakpai.github.io/domain-series</div>
  </body></html>`;
}

// Playwright's own browser in CI; a system Chrome where that is not installed.
let browser;
try {
  browser = await chromium.launch();
} catch {
  browser = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome' });
}
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
const wanted = process.argv.slice(2);
const todo = wanted.length ? cards.filter((c) => wanted.includes(c.name)) : cards;
if (wanted.length && todo.length !== wanted.length) throw new Error(`no card for: ${wanted.filter((w) => !cards.some((c) => c.name === w)).join(', ')}`);
for (const c of todo) {
  await page.setContent(html(c), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const file = path.join(outDir, `${c.name}.png`);
  await page.screenshot({ path: file });
  console.log('wrote', path.relative(root, file));
}
await browser.close();
