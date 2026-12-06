import { test, expect, type Page } from '@playwright/test';
import type { BusinessContext } from '../../src/lib/business/types';

const seed: BusinessContext = {
  id: 'business-forms', website: 'https://forms.example/', name: 'Formsmith',
  createdAt: '2026-12-06T10:00:00.000Z', updatedAt: '2026-12-06T10:00:00.000Z', revision: 1,
  notes: '', method: 'ai', warnings: [], socialLinks: [],
  facts: [
    { key: 'summary', label: 'What it does', value: 'Create forms without writing code.', kind: 'observed', evidence: [{ sourceId: 'p1', quote: 'Create forms without writing code.' }] },
    { key: 'audience', label: 'Who it is for', value: 'Small agencies collecting client requests.', kind: 'inferred', evidence: [{ sourceId: 'p1', quote: 'Forms for agencies and their clients.' }] },
    { key: 'offer', label: 'The offer', value: 'Unlimited forms and submissions.', kind: 'observed', evidence: [{ sourceId: 'p1', quote: 'Unlimited forms and submissions.' }] },
    { key: 'pricing', label: 'Pricing', value: 'Not found on the pages reviewed.', kind: 'unknown', evidence: [] },
  ],
  sources: [{ id: 'p1', url: 'https://forms.example/', title: 'Formsmith homepage', description: 'Create forms without writing code.', headings: ['Create a form'], text: 'Forms for agencies and their clients. Unlimited forms and submissions.', retrievedAt: '2026-12-06T10:00:00.000Z' }],
};

/** Every business endpoint is intercepted: browser tests cannot crawl or spend model credits. */
async function businessApi(page: Page, initial: BusinessContext[] = []) {
  const state = {
    businesses: structuredClone(initial), gets: 0,
    posts: [] as { url: string; businessId?: string }[], patches: [] as { notes: string; revision: number }[], deletes: 0,
    failStudy: false, postGate: undefined as Promise<void> | undefined,
  };
  await page.route('**/api/businesses/**', async route => {
    const request = route.request();
    const method = request.method();
    const pathname = new URL(request.url()).pathname;
    const collection = pathname === '/api/businesses/';
    const json = (body: unknown, status = 200) => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
    if (method === 'GET' && collection) { state.gets++; await json({ businesses: state.businesses }); return; }
    if (method === 'POST' && collection) {
      state.posts.push(request.postDataJSON());
      await state.postGate;
      if (state.failStudy) { await json({ error: 'This website could not be read. Your saved context is unchanged.' }, 422); return; }
      const current = state.businesses.find(item => item.id === seed.id);
      const business = { ...structuredClone(seed), notes: current?.notes ?? '', revision: current ? current.revision + 1 : 1, updatedAt: current ? '2026-12-06T12:00:00.000Z' : seed.updatedAt };
      state.businesses = [business, ...state.businesses.filter(item => item.id !== business.id)];
      await json({ business }); return;
    }
    const id = pathname.split('/').filter(Boolean).at(-1);
    const current = state.businesses.find(item => item.id === id);
    if (method === 'PATCH' && current) {
      const patch = request.postDataJSON() as { notes: string; revision: number };
      state.patches.push(patch);
      if (patch.revision !== current.revision) { await json({ error: 'The business changed. Reload and try again.' }, 409); return; }
      Object.assign(current, { notes: patch.notes, revision: current.revision + 1, notesUpdatedAt: '2026-12-06T11:00:00.000Z' });
      await json({ business: current }); return;
    }
    if (method === 'DELETE' && current) {
      state.deletes++; state.businesses = state.businesses.filter(item => item.id !== id);
      await json({ deleted: true }); return;
    }
    await json({ error: 'Unexpected test API request' }, 404);
  });
  return state;
}

async function visit(page: Page) {
  const response = await page.goto('/');
  expect(response?.ok()).toBe(true);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.getByText('Loading your saved businesses…', { exact: true })).toHaveCount(0);
}
const heading = (page: Page) => page.getByRole('heading', { name: 'Formsmith', exact: true });
const learn = (page: Page) => page.getByRole('button', { name: 'Learn my business', exact: true });

async function study(page: Page) {
  await page.getByLabel('Your website', { exact: true }).fill('forms.example');
  await learn(page).click();
  await expect(heading(page)).toBeVisible();
}

test('learning posts the URL once, announces progress, and shows saved context only after success', async ({ page }) => {
  const api = await businessApi(page);
  let release!: () => void;
  api.postGate = new Promise<void>(resolve => { release = resolve; });
  await visit(page);
  await page.getByLabel('Your website', { exact: true }).fill('  forms.example  ');
  const requested = page.waitForRequest(request => request.method() === 'POST' && request.url().endsWith('/api/businesses/'));
  await learn(page).focus();
  await learn(page).press('Enter');
  await requested;
  try {
    await expect(learn(page)).toHaveAttribute('aria-busy', 'true');
    await expect(page.locator('.learn-form').getByRole('status')).toHaveText('Reading your website and building your brief…');
    await expect(page.getByLabel('Your website', { exact: true })).toHaveAttribute('readonly', '');
    await expect(heading(page)).toHaveCount(0);
    await expect(page.getByText('Saved', { exact: true })).toHaveCount(0);
    await learn(page).evaluate((button: HTMLButtonElement) => { button.click(); button.click(); });
    expect(api.posts).toEqual([{ url: 'forms.example' }]);
  } finally { release(); }
  await expect(heading(page)).toBeVisible();
  await expect(heading(page)).toBeFocused();
  await expect(page.getByText('Saved', { exact: true })).toBeVisible();
  await expect(page.locator('.learn-form').getByRole('status')).toHaveText('Business context saved. You can come back to it in this browser.');
  await expect(learn(page)).not.toHaveAttribute('aria-busy', 'true');
  await expect(page.getByLabel('Your website', { exact: true })).toHaveValue('https://forms.example/');
  expect(api.posts).toHaveLength(1);
});

test('a saved business restores from the API after reload without studying it again', async ({ page }) => {
  const api = await businessApi(page);
  await visit(page); await study(page);
  await page.reload();
  await expect(heading(page)).toBeVisible();
  await expect(page.locator('.business-facts dd').filter({ hasText: 'Create forms without writing code.' })).toBeVisible();
  await expect(page.getByText('Working assumption · confirm with customers', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Copy context', exact: true })).toBeVisible();
  expect(api.gets).toBe(2); expect(api.posts).toHaveLength(1);
});

test('corrections are saved with their revision and survive refresh, reload, and context copying', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  const api = await businessApi(page, [seed]);
  await visit(page);
  await page.getByText('Add a correction', { exact: true }).click();
  const correction = 'Our main customers are independent design studios. We do not sell to enterprises.';
  await page.getByLabel('What should Stuff know or correct?', { exact: true }).fill(correction);
  const refresh = page.getByRole('button', { name: 'Refresh website', exact: true });
  await expect(refresh).toHaveAttribute('aria-disabled', 'true');
  await refresh.evaluate((button: HTMLButtonElement) => button.click());
  expect(api.posts).toHaveLength(0);
  await page.getByRole('button', { name: 'Save correction', exact: true }).click();
  await expect(page.locator('.learn-form').getByRole('status')).toHaveText('Correction saved. It stays with this business when you refresh the website.');
  expect(api.patches).toEqual([{ notes: correction, revision: 1 }]);
  await refresh.click();
  await expect(page.locator('.learn-form').getByRole('status')).toHaveText('Business context saved. You can come back to it in this browser.');
  expect(api.posts).toEqual([{ url: 'https://forms.example/', businessId: seed.id }]);
  expect(api.businesses[0].notes).toBe(correction); expect(api.businesses[0].revision).toBe(3);
  await page.reload(); await expect(heading(page)).toBeVisible();
  await page.getByText('Your corrections', { exact: true }).click();
  await expect(page.getByLabel('What should Stuff know or correct?', { exact: true })).toHaveValue(correction);
  await page.getByRole('button', { name: 'Copy context', exact: true }).click();
  await expect(page.getByText('Context copied. Paste it into your next AI conversation.', { exact: true })).toBeVisible();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toContain('Business context: Formsmith'); expect(copied).toContain(correction);
  expect(copied).toContain('Source: https://forms.example/'); expect(copied).toContain('Who it is for (inferred)');
});

test('a failed study keeps the last saved business and exposes a retryable error', async ({ page }) => {
  const api = await businessApi(page, [seed]); api.failStudy = true;
  await visit(page);
  await page.getByLabel('Your website', { exact: true }).fill('unreadable.example');
  await learn(page).click();
  await expect(page.getByRole('alert')).toHaveText('This website could not be read. Your saved context is unchanged.');
  await expect(heading(page)).toBeVisible();
  await expect(page.locator('.business-facts dd').filter({ hasText: 'Create forms without writing code.' })).toBeVisible();
  await expect(page.locator('.learn-form').getByRole('status')).toBeEmpty();
  await expect(learn(page)).not.toHaveAttribute('aria-busy', 'true');
  expect(api.businesses).toEqual([seed]);
  api.failStudy = false;
  await page.getByLabel('Your website', { exact: true }).fill('forms.example');
  await learn(page).click();
  await expect(page.getByRole('alert')).toHaveCount(0);
  await expect(page.locator('.learn-form').getByRole('status')).toContainText('Business context saved.');
});

test('forget requires confirmation and removal persists after reload', async ({ page }) => {
  const api = await businessApi(page, [seed]);
  await visit(page);
  const forget = page.getByRole('button', { name: 'Forget business', exact: true });
  page.once('dialog', async dialog => { expect(dialog.message()).toBe('Forget the saved context for Formsmith?'); await dialog.dismiss(); });
  await forget.click();
  await expect(heading(page)).toBeVisible(); expect(api.deletes).toBe(0);
  page.once('dialog', dialog => dialog.accept());
  await forget.click();
  await expect(heading(page)).toHaveCount(0);
  await expect(page.locator('.learn-form').getByRole('status')).toHaveText('Business context removed.');
  expect(api.deletes).toBe(1);
  await page.reload();
  await expect(page.getByText('Loading your saved businesses…', { exact: true })).toHaveCount(0);
  await expect(heading(page)).toHaveCount(0); expect(api.businesses).toEqual([]);
});

test('the compact flow fits a phone and is usable from the keyboard', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await businessApi(page); await visit(page);
  await expect(learn(page)).toBeInViewport();
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to content', exact: true })).toBeFocused();
  await page.keyboard.press('Enter'); await expect(page.locator('#main')).toBeFocused();
  await page.keyboard.press('Tab');
  const input = page.getByLabel('Your website', { exact: true });
  await expect(input).toBeFocused();
  const outline = await input.evaluate(element => ({ style: getComputedStyle(element).outlineStyle, width: getComputedStyle(element).outlineWidth }));
  expect(outline.style).not.toBe('none'); expect(parseFloat(outline.width)).toBeGreaterThan(0);
  await page.keyboard.type('forms.example'); await page.keyboard.press('Tab');
  await expect(learn(page)).toBeFocused(); await page.keyboard.press('Enter');
  await expect(heading(page)).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
  await page.getByText('1 pages read · sources', { exact: true }).focus();
  await page.keyboard.press('Enter');
  await expect(page.locator('.business-sources')).toHaveAttribute('open', '');
  await expect(page.locator('.business-sources').getByRole('link', { name: 'Formsmith homepage', exact: true })).toBeVisible();
});
