const pptxgen = require('pptxgenjs');
const { applyTheme } = require('/root/.claude/skills/synced/d8b79931-305e-452f-ba00-0b21be5005f7_0bdad186-0969-46f3-86aa-56d3dbbca31f/pptx/scripts/apply_theme.js');
const THEME = { name: 'Store014', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1B1F1D', lt1:'FFFFFF', dk2:'12372A', lt2:'EAF1EC', accent1:'1F6F54', accent2:'F2A541', accent3:'8DB8A5', accent4:'C4553B', accent5:'5B6B64', accent6:'D9E6DE', hlink:'1F6F54', folHlink:'5B6B64' } };
const W = 13.33, M = 0.6;
let NOTES = {}; const MISSING = [];
function setNotes(o) { NOTES = o; }
function note(s, key, extra) { const t = NOTES[key]; if (!t) MISSING.push(key); const parts = [t, extra].filter(Boolean); if (parts.length) s.addNotes(parts.join('\n\n')); }
function missing() { return MISSING; }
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
  note(s, 'title:' + name);
  return s;
}
function slide(p, t, notes) { const s = p.addSlide({ masterName: 'CONTENT' }); s.addText(t, { isTextBox: true, x: M, y: 0.4, w: 12.1, h: 0.9, fontFace: 'Cambria', fontSize: 34, bold: true, color: '12372A', margin: 0, valign: 'middle' }); note(s, t, notes ? 'Slide message: ' + notes : ''); return s; }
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
  T(s, lines.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < lines.length - 1, paraSpaceAfter: 10 } })), { x: M, y: 3.5, w: 11.5, h: 3, fontSize: 22, color: 'FFFFFF' }); note(s, head); return s; };

module.exports = { setNotes, missing, note, pptxgen, applyTheme, THEME, W, M, mk, T, title, slide, stat, card, bullets, flow, table, bar, save, END };
