import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';
import type { SkillRecord } from '../../src/types/catalog';

const root = process.cwd();
const skills: SkillRecord[] = JSON.parse(fs.readFileSync(path.join(root, 'data/catalog.json'), 'utf8'));
const categories: Array<{ id: string; label: string }> = JSON.parse(fs.readFileSync(path.join(root, 'data/categories.json'), 'utf8'));
const bySlug = new Map(skills.map(skill => [skill.slug, skill]));
const detailPath = (skill: SkillRecord) => `/skills/${skill.slug}/`;

async function visit(page: Page, url = '/skills/') {
  const response = await page.goto(url);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  return response;
}
function fixture(predicate: (skill: SkillRecord) => boolean, description: string) {
  const skill = skills.find(predicate);
  expect(skill, `The real catalog must contain ${description}`).toBeTruthy();
  return skill!;
}
async function visibleSkills(page: Page) {
  const hrefs = await page.locator('.skill-card-link').evaluateAll(links => links.map(link => (link as HTMLAnchorElement).pathname));
  return hrefs.map(href => {
    const skill = bySlug.get(href.split('/')[2]);
    expect(skill, `Rendered detail ${href} must belong to the imported snapshot`).toBeTruthy();
    return skill!;
  });
}

test('legacy directory bookmarks preserve their search on the new catalog route', async ({ page }) => {
  await visit(page, '/?q=email&category=email-lifecycle&sort=az');
  await expect(page).toHaveURL('http://127.0.0.1:4321/skills/?q=email&category=email-lifecycle&sort=az');
  await expect(page.getByLabel('Search skills', { exact: true })).toHaveValue('email');
  await expect(page.getByLabel('Sort by')).toHaveValue('az');
  await expect(page.locator('.catalog-filters > summary')).toContainText('Email & Lifecycle');
  for (const skill of await visibleSkills(page)) expect(skill.categories).toContain('email-lifecycle');
});

test('secondary category filters stay collapsed until requested on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await visit(page);
  const disclosure = page.locator('.catalog-filters');
  await expect(disclosure).not.toHaveAttribute('open');
  await expect(page.getByRole('button', { name: /^All skills/ })).not.toBeVisible();
  await page.locator('.catalog-filters > summary').click();
  await expect(disclosure).toHaveAttribute('open', '');
  await expect(page.getByRole('button', { name: /^All skills/ })).toBeVisible();
});

test('search reaches a unique skill beyond the first page without losing focus', async ({ page }) => {
  await visit(page);
  await expect(page.locator('.skill-card')).toHaveCount(36);
  const firstIds = new Set((await visibleSkills(page)).map(skill => skill.id));
  const target = fixture(skill => !firstIds.has(skill.id) && skills.filter(other => other.title === skill.title).length === 1, 'a unique title beyond the first 36 results');
  const search = page.getByLabel('Search skills', { exact: true });
  await search.fill(target.title.toUpperCase());
  await expect(page.locator('.skill-card-link').first()).toHaveAttribute('href', new RegExp(`/skills/${target.slug}/`));
  await expect(search).toBeFocused();
  await expect(page.getByLabel('Sort by')).toHaveValue('relevance');
  await expect(page).toHaveURL(/q=/);
  await page.getByRole('button', { name: 'Clear search', exact: true }).click();
  await expect(search).toHaveValue('');
  await expect(search).toBeFocused();
  await expect(page.locator('.skill-card')).toHaveCount(36);
});

test('search and category combine, survive reload, and preserve the detail return state', async ({ page }) => {
  await visit(page);
  await page.getByLabel('Search skills', { exact: true }).fill('email');
  const category = categories.find(item => item.id === 'email-lifecycle')!;
  await page.locator('.catalog-filters > summary').click();
  await page.getByRole('button', { name: new RegExp(`^${category.label}`) }).click();
  await expect(page).toHaveURL(/q=email&category=email-lifecycle/);
  const before = await page.locator('.skill-card-heading').allTextContents();
  expect(before.length).toBeGreaterThan(0);
  for (const skill of await visibleSkills(page)) expect(skill.categories).toContain(category.id);
  await page.reload();
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.getByLabel('Search skills', { exact: true })).toHaveValue('email');
  await expect(page.getByRole('button', { name: new RegExp(`^${category.label}`), includeHidden: true })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.skill-card-heading')).toHaveText(before);
  await page.locator('.skill-card-link').first().click();
  await expect(page.locator('#directory-back')).toHaveAttribute('href', '/skills/?q=email&category=email-lifecycle');
  await page.locator('#directory-back').click();
  await expect(page.getByLabel('Search skills', { exact: true })).toHaveValue('email');
  await expect(page.locator('.skill-card-heading')).toHaveText(before);
});

test('explicit alphabetical sorting is reflected in the shared URL', async ({ page }) => {
  await visit(page, '/skills/?q=copy');
  await page.getByLabel('Sort by').selectOption('az');
  await expect(page).toHaveURL(/q=copy&sort=az/);
  const titles = await page.locator('.skill-card-heading').allTextContents();
  expect(titles.length).toBeGreaterThan(1);
  expect(titles).toEqual([...titles].sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base', numeric: true })));
  await page.reload();
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.getByLabel('Sort by')).toHaveValue('az');
  await expect(page.locator('.skill-card-heading')).toHaveText(titles);
});

test('category history and pagination restore the previous result set', async ({ page }) => {
  await visit(page);
  const first = await page.locator('.skill-card-heading').allTextContents();
  await page.getByRole('button', { name: 'Next', exact: true }).click();
  await expect(page).toHaveURL(/page=2/);
  await expect(page.getByRole('navigation', { name: 'Result pages' })).toContainText('Page 2 of');
  const second = await page.locator('.skill-card-heading').allTextContents();
  expect(second).not.toEqual(first);
  await page.goBack();
  await expect(page.locator('.skill-card-heading')).toHaveText(first);
  await page.goForward();
  await expect(page.locator('.skill-card-heading')).toHaveText(second);
  const category = categories[0];
  await page.locator('.catalog-filters > summary').click();
  await page.getByRole('button', { name: new RegExp(`^${category.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`) }).click();
  await expect(page).not.toHaveURL(/page=2/);
  await expect(page.getByRole('navigation', { name: 'Result pages' })).toContainText('Page 1 of');
  await page.goBack();
  await expect(page.locator('.skill-card-heading')).toHaveText(second);
});

test('empty results have a working recovery action', async ({ page }) => {
  await visit(page, '/skills/?q=zzzz-no-such-marketing-skill-984728&category=paid-ads');
  await expect(page.getByRole('heading', { name: 'No skills found', exact: true })).toBeVisible();
  await expect(page.locator('.skill-card')).toHaveCount(0);
  await page.getByRole('button', { name: 'Clear filters', exact: true }).click();
  await expect(page).toHaveURL('http://127.0.0.1:4321/skills/');
  await expect(page.getByLabel('Search skills', { exact: true })).toBeFocused();
  await expect(page.locator('.skill-card')).toHaveCount(36);
});

test('invalid URL state falls back and excessively large pages clamp', async ({ page }) => {
  await visit(page, '/skills/?category=not-real&sort=not-real&page=-9');
  await expect(page).toHaveURL('http://127.0.0.1:4321/skills/');
  await expect(page.getByRole('navigation', { name: 'Result pages' })).toContainText('Page 1 of');
  await visit(page, '/skills/?page=99999');
  const lastPage = Math.ceil(skills.length / 36);
  await expect(page).toHaveURL(`http://127.0.0.1:4321/skills/?page=${lastPage}`);
  await expect(page.getByRole('button', { name: 'Next', exact: true })).toBeDisabled();
  await expect(page.locator('.skill-card')).toHaveCount(skills.length % 36 || 36);
});

test('source-only, single-file and multi-file pages expose appropriate actions', async ({ page }) => {
  const sourceOnly = fixture(skill => skill.instructions.availability === 'source-only', 'a source-only entry');
  await visit(page, detailPath(sourceOnly));
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(sourceOnly.title);
  await expect(page.getByText('Open the source to read or install this skill.', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Copy instructions', exact: true })).toHaveCount(0);
  await expect(page.getByRole('link', { name: 'View source' })).toHaveAttribute('href', sourceOnly.sourceUrl!);

  const single = fixture(skill => skill.package.kind === 'single-file' && skill.instructions.availability === 'included', 'a permitted single-file skill');
  await visit(page, detailPath(single));
  await expect(page.locator('.package-label')).toHaveText('Single file');
  await expect(page.getByRole('button', { name: 'Copy instructions', exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Supporting files', exact: true })).toHaveCount(0);

  const multi = fixture(skill => skill.package.kind === 'multi-file' && skill.instructions.availability === 'included', 'a permitted multi-file package');
  await visit(page, detailPath(multi));
  await expect(page.locator('.package-label')).toHaveText('Multi-file package');
  await expect(page.getByText(/Supporting files are required\. Copied instructions are not a full installation/)).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Supporting files', exact: true })).toBeVisible();
  expect(await page.locator('.file-list a').count()).toBeGreaterThan(1);
  const fileLinks = await page.locator('.file-list a').evaluateAll(links => links.map(link => (link as HTMLAnchorElement).href));
  expect(fileLinks.every(href => href.startsWith(`${multi.repository!.url}/blob/`))).toBe(true);
});

test('documented command copies exactly and links its evidence', async ({ page, context }) => {
  const skill = fixture(skill => skill.installMethods.length > 0, 'a documented install command');
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await visit(page, detailPath(skill));
  const method = skill.installMethods[0];
  await expect(page.locator('#install-command-0')).toHaveText(method.command);
  await expect(page.getByRole('link', { name: 'Installation documentation' }).first()).toHaveAttribute('href', method.documentationUrl);
  await page.getByRole('button', { name: 'Copy install command', exact: true }).first().click();
  await expect(page.getByText('Install command copied', { exact: true }).first()).toBeVisible();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(method.command);
});

test('instructions copy raw Markdown with the complete attribution notices', async ({ page, context }) => {
  const skill = fixture(skill => skill.instructions.availability === 'included' && skill.license.noticePaths.length > 0, 'instructions with license notices');
  const raw = fs.readFileSync(path.join(root, skill.instructions.localPath!), 'utf8');
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await visit(page, detailPath(skill));
  await page.getByRole('button', { name: 'Copy instructions', exact: true }).click();
  await expect(page.getByText('Instructions copied', { exact: true })).toBeVisible();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied.startsWith(raw)).toBe(true);
  expect(copied).toContain(skill.sourceUrl);
  expect(copied).toContain(skill.author.name);
  for (const notice of skill.license.noticePaths) expect(copied).toContain(fs.readFileSync(path.join(root, notice), 'utf8'));
  expect(copied).toBe(await page.locator('#raw-instructions').textContent());
});

test('copy keeps keyboard focus and ignores repeated activation while pending', async ({ page }) => {
  const skill = fixture(skill => skill.instructions.availability === 'included', 'copyable instructions');
  await page.addInitScript(() => {
    const state = window as typeof window & { copyCalls: number; finishCopy: () => void };
    state.copyCalls = 0;
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: { writeText: () => {
        state.copyCalls += 1;
        return new Promise<void>(resolve => { state.finishCopy = resolve; });
      } },
    });
  });
  await visit(page, detailPath(skill));
  const copy = page.getByRole('button', { name: 'Copy instructions', exact: true });
  await copy.focus();
  await copy.press('Enter');
  await expect(copy).toHaveAttribute('aria-disabled', 'true');
  await expect(copy).toBeFocused();
  await copy.press('Enter');
  expect(await page.evaluate(() => (window as typeof window & { copyCalls: number }).copyCalls)).toBe(1);
  await page.evaluate(() => (window as typeof window & { finishCopy: () => void }).finishCopy());
  await expect(page.getByText('Instructions copied', { exact: true })).toBeVisible();
  await expect(copy).toBeFocused();
  await expect(copy).not.toHaveAttribute('aria-disabled', 'true');
});

test('clipboard rejection shows a manual fallback and never a success message', async ({ page }) => {
  const skill = fixture(skill => skill.instructions.availability === 'included', 'copyable instructions');
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async () => { throw new DOMException('Denied', 'NotAllowedError'); } } });
  });
  await visit(page, detailPath(skill));
  await page.getByRole('button', { name: 'Copy instructions', exact: true }).click();
  await expect(page.getByText('Couldn’t copy. Select the text below and copy it manually.', { exact: true })).toBeVisible();
  await expect(page.getByText('Instructions copied', { exact: true })).toHaveCount(0);
  const fallback = page.getByLabel('Copy manually', { exact: true });
  await expect(fallback).toBeVisible();
  await expect(fallback).toBeFocused();
  const raw = (await page.locator('#raw-instructions').textContent())!;
  await expect(fallback).toHaveValue(raw);
  expect(await fallback.evaluate((el: HTMLTextAreaElement) => [el.selectionStart, el.selectionEnd])).toEqual([0, raw.length]);
});

test('direct detail links reject external return destinations and have stable canonicals', async ({ page }) => {
  const skill = skills[0];
  for (const from of ['https://evil.example/', '//evil.example/', '/about/', '/\\evil.example/']) {
    await visit(page, `${detailPath(skill)}?from=${encodeURIComponent(from)}`);
    await expect(page.locator('#directory-back')).toHaveAttribute('href', '/skills/');
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', `https://stuff.marketing${detailPath(skill)}`);
  }
});

test('About, source reports and a real 404 are reachable', async ({ page }) => {
  await visit(page, '/about/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(page.locator('main')).toContainText('Stuff');
  await expect(page.getByRole('link', { name: 'import report', exact: true })).toHaveAttribute('href', '/import-report.txt');
  const manifest = await page.request.get('/import-manifest.json');
  expect(manifest.ok()).toBe(true);
  expect((await manifest.json()).includedCount).toBe(skills.length);
  const response = await visit(page, '/skills/this-skill-does-not-exist-598172/');
  expect(response?.status()).toBe(404);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('This page isn’t here');
  await page.getByRole('link', { name: 'Browse all skills' }).click();
  await expect(page.getByLabel('Search skills', { exact: true })).toBeVisible();
});

test('keyboard users can skip navigation, filter and open a skill with visible focus', async ({ page }) => {
  await visit(page);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to content', exact: true })).toBeFocused();
  await expect(page.getByRole('link', { name: 'Skip to content', exact: true })).toBeVisible();
  await page.keyboard.press('Enter');
  await expect(page.locator('#main')).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByLabel('Search skills', { exact: true })).toBeFocused();
  const outline = await page.getByLabel('Search skills', { exact: true }).evaluate(el => ({ width: getComputedStyle(el).outlineWidth, style: getComputedStyle(el).outlineStyle }));
  expect(outline.style).not.toBe('none');
  expect(parseFloat(outline.width)).toBeGreaterThan(0);
  await page.keyboard.type('email');
  await expect(page.getByLabel('Search skills', { exact: true })).toBeFocused();
  await page.locator('.skill-card-link').first().focus();
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/\/skills\//);
});

for (const width of [390, 768, 1440]) {
  test(`directory and long detail content stay within the ${width}px viewport`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    const longTitle = [...skills].sort((a, b) => b.title.length - a.title.length)[0];
    const longBody = fixture(skill => skill.instructions.availability === 'included' && skill.package.kind === 'multi-file', 'a detailed package for responsive verification');
    for (const url of ['/skills/', detailPath(longTitle), detailPath(longBody), '/about/']) {
      await visit(page, url);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      expect(overflow, `${url} must not scroll horizontally at ${width}px`).toBeLessThanOrEqual(1);
      await expect(page.getByRole('link', { name: 'stuff.marketing', exact: true })).toBeVisible();
    }
  });
}

test('the static directory and detail remain useful without JavaScript', async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto('http://127.0.0.1:4321/skills/');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Marketing skills');
  await expect(page.locator('.skill-card')).toHaveCount(36);
  await page.locator('.skill-card-link').first().click();
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(page.getByRole('link', { name: 'View source' })).toBeVisible();
  await context.close();
});
