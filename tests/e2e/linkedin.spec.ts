import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

// The published posts carry the LinkedIn article's title, date and text exactly as published.
// tests/fixtures/linkedin.json holds what LinkedIn's data export has for each one.
const published: { slug: string; title: string; date: string; text: string }[] = JSON.parse(
  readFileSync(new URL('../fixtures/linkedin.json', import.meta.url), 'utf8'),
);
// Spacing and typographic quotes differ between the two renderers; the characters must not.
const flat = (t: string) => t.replace(/[’‘]/g, "'").replace(/[“”]/g, '"').replace(/…/g, '...').replace(/\s+/g, '');

for (const a of published) {
  test(`${a.slug} reads as published on LinkedIn`, async ({ page }) => {
    await page.goto(`${a.slug}/`);
    expect(flat(await page.locator('h1').innerText())).toBe(flat(a.title));
    await expect(page.locator('.byline time')).toHaveAttribute('datetime', a.date);
    // The article's own words: everything between the header and the part list, without list numbers.
    const body = await page.locator('article').evaluate((el) => {
      const copy = el.cloneNode(true) as HTMLElement;
      copy.querySelectorAll('header, nav, figure, aside, script, style').forEach((n) => n.remove());
      return copy.textContent ?? '';
    });
    expect(flat(body)).toBe(flat(a.text));
  });
}
