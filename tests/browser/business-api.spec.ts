import { test, expect } from '@playwright/test';

/** Exercise the built Node adapter, not mocks: localhost is rejected before any crawl. */
test('the real API accepts the browser origin, keeps its owner cookie private, and rejects private websites', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('Loading your saved businesses…', { exact: true })).toHaveCount(0);
  const owner = (await page.context().cookies()).find(cookie => cookie.name === 'stuff_business_owner');
  expect(owner?.httpOnly).toBe(true);
  expect(owner?.sameSite).toBe('Strict');
  expect(await page.evaluate(() => document.cookie)).not.toContain('stuff_business_owner');
  await page.getByLabel('Your website', { exact: true }).fill('http://127.0.0.1');
  const result = page.waitForResponse(response => response.url().endsWith('/api/businesses/') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Learn my business', exact: true }).click();
  expect((await result).status()).toBe(422);
  await expect(page.getByRole('alert')).toContainText('Only public websites can be studied.');
  await expect(page.getByLabel('Your website', { exact: true })).toHaveValue('http://127.0.0.1');
  await expect(page.getByText('Saved', { exact: true })).toHaveCount(0);
  const saved = await page.request.get('/api/businesses/');
  expect(saved.headers()['cache-control']).toContain('no-store');
  expect(await saved.json()).toEqual({ businesses: [] });
});

test('the real API refuses cross-origin mutations before research starts', async ({ request }) => {
  const response = await request.post('/api/businesses/', {
    headers: { Origin: 'https://unrelated.example' }, data: { url: 'https://tally.so' },
  });
  expect(response.status()).toBe(403);
  expect(await response.json()).toEqual({ error: 'Open Stuff in this browser before making changes.' });
});

test('the configured HTTPS host works through a reverse proxy and sets a secure owner cookie', async ({ request }) => {
  const headers = { Host: 'stuff.marketing', 'X-Forwarded-Host': 'stuff.marketing', 'X-Forwarded-Proto': 'https', Origin: 'https://stuff.marketing' };
  const response = await request.post('/api/businesses/', { headers, data: { url: 'http://127.0.0.1' } });
  expect(response.status()).toBe(422);
  expect(await response.json()).toMatchObject({ error: expect.stringContaining('Only public websites') });
  const cookie = response.headers()['set-cookie'];
  expect(cookie).toMatch(/; Secure/i);
  expect(cookie).toMatch(/; HttpOnly/i);
});
