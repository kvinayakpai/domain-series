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

// The later run by Claude model and the test on new questions, written by post_numbers_effort.py.
const later = JSON.parse(readFileSync(new URL('../../src/data/industry-effort.json', import.meta.url), 'utf8'));

test('the industry benchmark post quotes the later run and the new questions', async ({ page }) => {
  const text = await articleText(page, 'made-up-answers-on-real-data/');
  const f = later.first, h = later.holdout;
  expect(f['all-layers'].made_up_or_stand_in).toBe(0);
  expect(h['all-schema'].made_up).toBe(0);
  for (const s of [
    `Haiku made up ${f['haiku-schema'].made_up}, all on`,
    `were ${f['opus-schema'].standin_passed_off} for Opus, ${f['sonnet-schema'].standin_passed_off} for Sonnet and ${f['haiku-schema'].standin_passed_off} for Haiku`,
    `there were ${f['all-schema'].made_up_or_stand_in} in ${f['all-schema'].n_answered} answers`,
    `fell from ${f['all-schema'].standin_passed_off} of ${f['all-schema'].p_answered} to ${f['all-layers'].standin_passed_off}`,
    `0 of ${later.nvidia_layers.n_answered}`,
    `Of ${h['all-layers'].a_answered} answerable replies with them, ${h['all-layers'].a_not_right} were not scored right`,
    `In ${h['all-layers'].a_labelled_stand_in} the number was right`,
    ...[['opus', 'Opus 5.5'], ['sonnet', 'Sonnet 5.5'], ['haiku', 'Haiku 5.5']].map(([k, name]) =>
      `${name} ${h[`${k}-schema`].made_up} / ${h[`${k}-layers`].made_up} ${h[`${k}-schema`].a_right} / ${h[`${k}-layers`].a_right}`),
  ]) expect(text).toContain(s);
});

test('the industry benchmark posts quote the NVIDIA layers totals', async ({ page }) => {
  const t = data.totals;
  expect(sum0(data.models.filter((x: { key: string }) => x.key !== 'claude'))).toBe(0);
  const u = m.ultra, l = m.lightning, x = m.minimax;
  const text = await articleText(page, 'made-up-answers-on-real-data/');
  for (const s of [
    `none of them made up an answer, 0 of ${t.nvidia_layers_n_answered}. Without the layers they made up ${t.nvidia_made_up} of ${t.nvidia_n_answered}`,
    `Nemotron Ultra went from ${u.all.made_up} of ${u.all.n_answered} to 0 of ${u.layers.n_answered}, Lightning from ${l.all.made_up} of ${l.all.n_answered} to 0 of ${l.layers.n_answered}, and MiniMax from ${x.all.made_up} of ${x.all.n_answered} to 0 of ${x.layers.n_answered}`,
    `Nemotron Lightning got ${l.layers.a_right} of the ${l.layers.a_answered} answerable questions it replied to right, refused ${l.layers.a_refused} and got ${l.layers.a_wrong} wrong`,
    `Nemotron Ultra got ${u.layers.a_right} of ${u.layers.a_answered}`,
    `left ${m.mistral.layers.unanswered} and ${m.kimi.layers.unanswered} of their ${m.kimi.layers.questions} questions without an answer`,
  ]) expect(text).toContain(s);
  const which = await articleText(page, 'which-ai-model-for-which-job/');
  expect(which).toContain(`the five NVIDIA-hosted models made up none either, 0 of ${t.nvidia_layers_n_answered}`);
});

const sum0 = (xs: { layers: { made_up: number } }[]) => xs.reduce((a, y) => a + y.layers.made_up, 0);
