import { test, expect, type Page } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';

const portableSkill = fs.readFileSync(path.join(process.cwd(), 'public/stuff.txt'), 'utf8');

async function home(page: Page) {
  const response = await page.goto('/');
  expect(response?.ok()).toBe(true);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
}

test('Stuff is the main product with setup and the skill library reachable', async ({ page }) => {
  await home(page);
  await expect(page).toHaveTitle(/Stuff/);
  await expect(page).not.toHaveTitle(/alijan\.marketing/);
  await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', 'https://stuff.marketing/');
  await expect(page.getByRole('button', { name: 'Copy Stuff', exact: true })).toBeVisible();
  await expect(page.locator('body')).not.toContainText('alijan.marketing');
  const navigation = page.getByRole('navigation', { name: 'Main navigation' });
  await expect(navigation.getByRole('link', { name: 'Stuff', exact: true })).toHaveAttribute('aria-current', 'page');
  await navigation.getByRole('link', { name: 'Setup', exact: true }).click();
  await expect(page).toHaveURL(/\/setup\/$/);
  await expect(page.getByRole('main')).toContainText(/memory/i);
  await expect(page.getByRole('main')).toContainText(/Treg/);
  await expect(page.locator('body')).not.toContainText('alijan.marketing');
  await navigation.getByRole('link', { name: 'Skills', exact: true }).click();
  await expect(page).toHaveURL(/\/skills\/$/);
  await expect(page.getByLabel('Search skills', { exact: true })).toBeVisible();
});

test('Copy Stuff loads only on demand and copies the complete edition without losing focus', async ({ page, context }) => {
  let artifactRequests = 0;
  page.on('request', request => {
    if (new URL(request.url()).pathname === '/stuff.txt') artifactRequests++;
  });
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await home(page);
  expect(artifactRequests).toBe(0);
  const copy = page.getByRole('button', { name: 'Copy Stuff', exact: true });
  await copy.focus();
  await copy.press('Enter');
  await expect(page.getByText('Stuff copied. Paste it into a new ChatGPT or Claude conversation, then add your task.', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(portableSkill);
  expect(artifactRequests).toBe(1);
  await expect(copy).toBeFocused();
  await expect(copy).not.toHaveAttribute('aria-busy', 'true');
  await expect(page.getByLabel('Copy manually', { exact: true })).toHaveCount(0);
});

for (const clipboardState of ['denied', 'unavailable'] as const) {
  test(`Copy Stuff provides the exact selected text when the clipboard is ${clipboardState}`, async ({ page }) => {
    await page.addInitScript(state => {
      const reject = async () => { throw new DOMException('Denied', 'NotAllowedError'); };
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: state === 'unavailable' ? undefined : { write: reject, writeText: reject },
      });
    }, clipboardState);
    await home(page);
    await page.getByRole('button', { name: 'Copy Stuff', exact: true }).click();
    await expect(page.getByText('Couldn’t copy. Select the text below and copy it manually.', { exact: true })).toBeVisible();
    const fallback = page.getByLabel('Copy manually', { exact: true });
    await expect(fallback).toBeVisible();
    await expect(fallback).toHaveValue(portableSkill);
    await expect(fallback).toBeFocused();
    expect(await fallback.evaluate((element: HTMLTextAreaElement) => [element.selectionStart, element.selectionEnd])).toEqual([0, portableSkill.length]);
    await expect(page.getByText(/^Stuff copied\./)).toHaveCount(0);
  });
}

test('a failed skill fetch offers a direct link and can be retried without false success', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await page.route('**/stuff.txt', route => route.fulfill({ status: 503, contentType: 'text/plain', body: 'Temporarily unavailable' }));
  await home(page);
  const copy = page.getByRole('button', { name: 'Copy Stuff', exact: true });
  await copy.click();
  await expect(page.getByText('Couldn’t load the text. Try again or open the text directly.', { exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Open plain text', exact: true })).toHaveAttribute('href', '/stuff.txt');
  await expect(page.getByLabel('Copy manually', { exact: true })).toHaveCount(0);
  await expect(page.getByText(/^Stuff copied\./)).toHaveCount(0);
  await expect(copy).not.toHaveAttribute('aria-busy', 'true');
  await page.unroute('**/stuff.txt');
  await copy.click();
  await expect(page.getByText(/^Stuff copied\./)).toBeVisible();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(portableSkill);
});

test('repeated activation during a pending fetch makes one request and keeps focus', async ({ page }) => {
  let artifactRequests = 0;
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async () => {} } });
  });
  await page.route('**/stuff.txt', async route => {
    artifactRequests++;
    await held;
    await route.fulfill({ status: 200, contentType: 'text/plain', body: portableSkill });
  });
  await home(page);
  const copy = page.getByRole('button', { name: 'Copy Stuff', exact: true });
  await copy.focus();
  const requested = page.waitForRequest('**/stuff.txt');
  await copy.press('Enter');
  await requested;
  await expect(copy).toHaveAttribute('aria-busy', 'true');
  await expect(copy).toBeFocused();
  await copy.evaluate((element: HTMLButtonElement) => { element.click(); element.click(); });
  release();
  await expect(page.getByText(/^Stuff copied\./)).toBeVisible();
  expect(artifactRequests).toBe(1);
  await expect(copy).toBeFocused();
});

test('the Stuff homepage fits a phone viewport with its main action reachable', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await home(page);
  await expect(page.getByRole('button', { name: 'Copy Stuff', exact: true })).toBeInViewport();
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
});

test('the paste edition remains reachable without JavaScript', async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  try {
    const page = await context.newPage();
    await page.goto('http://127.0.0.1:4321/');
    const rawLink = page.getByRole('link', { name: 'Open the skill text', exact: true });
    await expect(rawLink).toBeVisible();
    await expect(rawLink).toHaveAttribute('href', '/stuff.txt');
    const response = await page.request.get('http://127.0.0.1:4321/stuff.txt');
    expect(response.ok()).toBe(true);
    expect(await response.text()).toBe(portableSkill);
  } finally {
    await context.close();
  }
});
