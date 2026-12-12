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
