import { chromium } from '@playwright/test';
import fs from 'node:fs';

const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
const capture = fs.existsSync('.cache/spacing-capture.js') ? fs.readFileSync('.cache/spacing-capture.js', 'utf8') : null;
const catalog = JSON.parse(fs.readFileSync('data/catalog.json', 'utf8'));
fs.mkdirSync('.cache', { recursive: true });
const states = [];
const errors = [];
fs.mkdirSync('docs/screenshots', { recursive: true });
for (const width of [1440, 1728, 768, 390]) {
  const context = await browser.newContext({ viewport: { width, height: 1000 }, hasTouch: width === 390, isMobile: width === 390 });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  await page.goto('http://127.0.0.1:4321/');
  await page.waitForSelector('astro-island:not([ssr])');
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `docs/screenshots/directory-${width}.png` });
  if (capture && width !== 768) states.push(await page.evaluate(capture));
  const geometry = await page.evaluate(() => ({ overflow: document.documentElement.scrollWidth - innerWidth, font: getComputedStyle(document.body).fontFamily }));
  console.log(JSON.stringify({ width, ...geometry }));
  if (width === 390 || width === 1440) {
    await page.getByLabel('Search skills', { exact: true }).fill('copywriting');
    await page.screenshot({ path: `docs/screenshots/search-${width}.png` });
    const skill = catalog.find(s => s.instructions.availability === 'included' && s.package.kind === 'multi-file') || catalog[0];
    await page.goto(`http://127.0.0.1:4321/skills/${skill.slug}/`);
    await page.screenshot({ path: `docs/screenshots/detail-${width}.png` });
    console.log(JSON.stringify({ detail: skill.slug, width, overflow: await page.evaluate(() => document.documentElement.scrollWidth - innerWidth) }));
  }
  await context.close();
}
fs.writeFileSync('.cache/spacing-states.json', JSON.stringify(states));
fs.writeFileSync('docs/screenshots/browser-observations.json', JSON.stringify({ errors }, null, 2));
await browser.close();
if (errors.length) process.exitCode = 1;
