import { test, expect } from '@playwright/test';

// Every post ends with a map of the whole series, so no post reads as standalone: all seasons, this
// post's season and part open, this post marked. Checked on a post from each season, start parts included.
const cases = [
  { slug: 'why-domain', season: 'Season 1: Store 014' },
  { slug: 'otif', season: 'Season 1: Store 014' },
  { slug: 'same-question-same-answer', season: 'Season 2: Ontology', part: 'Making it say no record', place: 'post 1 of 8' },
  { slug: 'does-the-ontology-format-matter', season: 'Season 2: Ontology', part: 'Making it say no record', place: 'post 8 of 8' },
];

for (const c of cases) {
  test(`${c.slug}/ ends with the whole series map`, async ({ page }) => {
    await page.goto(`${c.slug}/`);
    const map = page.locator('nav.series-map');
    await expect(map).toHaveCount(1);
    // Below the post, above Previous and Next.
    expect(await map.evaluate((m) => {
      const a = document.querySelector('article')!;
      const pager = document.querySelector('nav.pager');
      return Boolean(a.compareDocumentPosition(m) & Node.DOCUMENT_POSITION_FOLLOWING)
        && (!pager || Boolean(m.compareDocumentPosition(pager) & Node.DOCUMENT_POSITION_FOLLOWING));
    })).toBe(true);
    await expect(map.locator('ol.seasons > li')).toHaveCount(3);
    await expect(map.locator('ol.seasons > li > details[open] > summary')).toContainText(c.season);
    await expect(map.locator('li[aria-current="page"]')).toHaveCount(1);
    if (c.part) await expect(map.locator('.lead')).toContainText(`part “${c.part}”, ${c.place}`);
  });
}
