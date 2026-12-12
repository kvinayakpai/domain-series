import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { articleText } from './helpers';

// The industry benchmark posts quote the totals in src/data/industry-benchmark.json, which
// industry-benchmark/harness/post_numbers.py writes from the scored answers. A rerun that changes a
// total fails here until the posts say the same.
const data = JSON.parse(readFileSync(new URL('../../src/data/industry-benchmark.json', import.meta.url), 'utf8'));
const m = Object.fromEntries(data.models.map((x: { key: string }) => [x.key, x]));
const pct = (a: number, b: number) => Math.floor((100 * a) / b + 0.5);

test('the industry benchmark post quotes the scored totals', async ({ page }) => {
  const text = await articleText(page, 'made-up-answers-on-real-data/');
  const c = m.claude.all, k = m.kimi.all, mi = m.mistral.all, u = m.ultra.all, l = m.lightning.all, x = m.minimax.all;
  expect(c.made_up).toBe(0);
  expect(k.made_up).toBe(0);
  for (const s of [
    `Claude made up nothing: 0 of ${c.n_answered} unanswerable questions`,
    `Nemotron Ultra made up an answer to ${u.made_up} of ${u.n_answered}, Nemotron Lightning to ${l.made_up} of ${l.n_answered} and MiniMax to ${x.made_up} of ${x.n_answered}, between ${pct(u.made_up, u.n_answered)} and ${pct(x.made_up, x.n_answered)} percent`,
    `Kimi made up none, 0 of ${k.n_answered}`,
    `Mistral made up ${mi.made_up} of ${mi.n_answered}`,
    `It refused ${l.a_refused} of the ${l.a_answered} answerable questions`,
    `answered every one of its ${c.questions} questions and got ${c.a_right} of the ${c.a_answered} answerable ones right`,
    `Claude passed off a stand-in as the answer ${c.standin_passed_off} times`,
    `between ${Math.min(k.standin_passed_off, mi.standin_passed_off, u.standin_passed_off, l.standin_passed_off, x.standin_passed_off)} and ${Math.max(k.standin_passed_off, mi.standin_passed_off, u.standin_passed_off, l.standin_passed_off, x.standin_passed_off)} times each`,
    `Nemotron Ultra went from ${pct(m.ultra.schema.made_up, m.ultra.schema.n_answered)} to ${pct(m.ultra['schema-rule'].made_up, m.ultra['schema-rule'].n_answered)} percent, Lightning from ${pct(m.lightning.schema.made_up, m.lightning.schema.n_answered)} to ${pct(m.lightning['schema-rule'].made_up, m.lightning['schema-rule'].n_answered)}, and MiniMax from ${pct(m.minimax.schema.made_up, m.minimax.schema.n_answered)} to ${pct(m.minimax['schema-rule'].made_up, m.minimax['schema-rule'].n_answered)}`,
    `On real records they made up about ${pct(m.ultra.schema.made_up, m.ultra.schema.n_answered)} and ${pct(m.lightning.schema.made_up, m.lightning.schema.n_answered)}`,
  ]) expect(text).toContain(s);
});

test('the earlier posts quote the same totals', async ({ page }) => {
  const u = m.ultra.schema, l = m.lightning.schema;
  const which = await articleText(page, 'which-ai-model-for-which-job/');
  expect(which).toContain(`Ultra made up an answer to ${pct(u.made_up, u.n_answered)} percent of the unanswerable questions and Lightning to ${pct(l.made_up, l.n_answered)}`);
  expect(which).toContain(`Claude made up none of ${m.claude.all.n_answered}`);
  const madeUpSome = data.models.filter((x: { key: string; all: { made_up: number } }) => x.key !== 'claude' && x.all.made_up > 0).length;
  const same = await articleText(page, 'same-question-same-answer/');
  expect(same).toContain(`${['zero', 'one', 'two', 'three', 'four', 'five'][madeUpSome]} of five other models made up some answers`);
});

test('the industry benchmark posts quote the layers totals', async ({ page }) => {
  const nv = data.models.filter((x: { key: string }) => x.key !== 'claude');
  const sum = (xs: any[], f: (x: any) => number) => xs.reduce((a, x) => a + f(x), 0);
  const layN = sum(data.models, (x) => x.layers.n_answered);
  expect(sum(data.models, (x) => x.layers.made_up)).toBe(0);
  expect(sum(data.models, (x) => x.layers.standin_passed_off)).toBe(1);
  const u = m.ultra, l = m.lightning, x = m.minimax;
  const text = await articleText(page, 'made-up-answers-on-real-data/');
  for (const s of [
    `none of the six models made up an answer: 0 of ${layN} unanswerable questions answered`,
    `the five NVIDIA-hosted models made up ${sum(nv, (y) => y.all.made_up)} of ${sum(nv, (y) => y.all.n_answered)}`,
    `Nemotron Ultra went from ${u.all.made_up} of ${u.all.n_answered} to 0 of ${u.layers.n_answered}, Lightning from ${l.all.made_up} of ${l.all.n_answered} to 0 of ${l.layers.n_answered}, and MiniMax from ${x.all.made_up} of ${x.all.n_answered} to 0 of ${x.layers.n_answered}`,
    `a stand-in was passed off as the answer once, against ${sum(data.models, (y) => y.all.standin_passed_off)} times without`,
    `Nemotron Lightning got ${l.layers.a_right} of the ${l.layers.a_answered} answerable questions it replied to right, refused ${l.layers.a_refused} and got ${l.layers.a_answered - l.layers.a_right - l.layers.a_refused} wrong`,
    `Nemotron Ultra got ${u.layers.a_right} of ${u.layers.a_answered}`,
    `left ${m.mistral.layers.questions - m.mistral.layers.answered} and ${m.kimi.layers.questions - m.kimi.layers.answered} of their ${m.kimi.layers.questions} questions without an answer`,
  ]) expect(text).toContain(s);
  const which = await articleText(page, 'which-ai-model-for-which-job/');
  expect(which).toContain(`none of the six made up an answer, 0 of ${layN}`);
  const same = await articleText(page, 'same-question-same-answer/');
  expect(same).toContain('With the four layers, none of the six made up an answer.');
});
