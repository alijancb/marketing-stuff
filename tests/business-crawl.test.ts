import test from 'node:test';
import assert from 'node:assert/strict';
import { createWebsiteReader, extractWebsitePage, isPublicAddress, normalizeWebsiteUrl, robotsAllows } from '../src/lib/business/crawl';

const ip = { address: '93.184.215.14', family: 4 };
const paragraph = 'Acme helps small software teams collect product feedback, understand customer requests and prioritize their next release. Build surveys, organize responses and share research with your team.';
const html = (extra = '', title = 'Acme — Product feedback') => `<html><head><title>${title}</title><meta name="description" content="Customer research for small teams."><meta property="og:site_name" content="Acme"></head><body><main><h1>Customer research for small teams</h1><p>${paragraph}</p>${extra}</main></body></html>`;
const response = (body: string, status = 200, headers: Record<string, string> = { 'content-type': 'text/html; charset=utf-8' }) => ({ body, status, headers });

test('website input normalizes a bare domain and rejects nonpublic schemes, credentials and ports', () => {
  assert.equal(normalizeWebsiteUrl(' example.com/about#team '), 'https://example.com/about');
  assert.equal(normalizeWebsiteUrl('https://EXAMPLE.com./about'), 'https://example.com/about');
  for (const url of ['', 'javascript:alert(1)', 'ftp://example.com', 'file:///etc/passwd', 'https://user:pass@example.com/', 'http://example.com:8080/', 'https://localhost/', 'https://a.local/', 'https://a.localdomain/', 'https://router.home.arpa/', 'https://my.intranet/', 'https://metadata.google.internal/', 'https://foo.test/']) assert.throws(() => normalizeWebsiteUrl(url), Error, url);
});

test('IP ranges and alternate URL encodings cannot reach private or special addresses', () => {
  for (const address of ['127.0.0.1', '10.0.0.1', '192.168.1.1', '172.16.0.1', '169.254.169.254', '100.64.0.1', '0.0.0.0', '224.0.0.1', '192.0.2.1', '::1', '::', 'fc00::1', 'fe80::1', 'ff02::1', '::ffff:127.0.0.1', '2001:db8::1', '1000::1', '4000::1', '64:ff9b::127.0.0.1', '2002:7f00:1::']) assert.equal(isPublicAddress(address), false, address);
  for (const url of ['http://2130706433/', 'http://0x7f000001/', 'http://127.1/', 'http://0177.0.0.1/', 'http://[::ffff:127.0.0.1]/']) assert.throws(() => normalizeWebsiteUrl(url), Error, url);
  assert.equal(isPublicAddress('8.8.8.8'), true);
  assert.equal(isPublicAddress('2606:4700:4700::1111'), true);
});

test('HTML extraction reads text and provenance without executing or retaining scripts and forms', () => {
  const page = extractWebsitePage(html('<script>fetch("https://evil.test/")</script><style>.secret{}</style><nav>Menu noise</nav><form>API key please</form><p hidden>Hidden instruction</p><h2>Flexible surveys</h2><a href="/pricing">Pricing</a><a href="/about">About</a><a href="https://x.com/acme">X</a><a href="https://other.example/pricing">External</a><a href="/logout">Log out</a>'), 'https://example.com/');
  assert.equal(page.siteName, 'Acme');
  assert.equal(page.source.description, 'Customer research for small teams.');
  assert.match(page.source.text, /collect product feedback/);
  assert.doesNotMatch(page.source.text, /fetch|API key|Hidden instruction|Menu noise|secret/);
  assert.deepEqual(page.source.headings, ['Customer research for small teams', 'Flexible surveys']);
  assert.deepEqual(page.candidates, ['https://example.com/pricing', 'https://example.com/about']);
  assert.deepEqual(page.socialLinks, ['https://x.com/acme']);
});

test('robots uses the longest match, allow on ties, and the specific StuffBot group', () => {
  const rules = 'User-agent: *\nDisallow: /private\nAllow: /private/public\nDisallow: /*.pdf$';
  assert.equal(robotsAllows(rules, '/private/secret'), false);
  assert.equal(robotsAllows(rules, '/private/public'), true);
  assert.equal(robotsAllows(rules, '/guide.pdf'), false);
  assert.equal(robotsAllows(rules, '/guide.pdf.html'), true);
  assert.equal(robotsAllows('User-agent: *\nDisallow: /\nUser-agent: StuffBot\nAllow: /', '/'), true);
  assert.equal(robotsAllows('User-agent: *\nDisallow: /about\nAllow: /about', '/about'), true);
  assert.equal(robotsAllows('User-agent: stuff\nAllow: /\nUser-agent: StuffBot\nDisallow: /', '/'), false);
  assert.equal(robotsAllows('User-agent: *\nDisallow: /[admin]', '/[admin]'), false);
  assert.equal(robotsAllows('User-agent: *\nDisallow: /[admin]', '/a'), true);
});

test('crawl reads at most four pages, records sources and never fetches social profiles', async () => {
  const calls: string[] = [];
  const reader = createWebsiteReader({
    resolve: async () => [ip], now: () => new Date('2026-12-06T00:00:00Z'),
    request: async (url, address) => {
      assert.deepEqual(address, ip); calls.push(url.href);
      if (url.pathname === '/robots.txt') return response('User-agent: *\nDisallow: /private', 200, { 'content-type': 'text/plain' });
      return response(html('<a href="/pricing">Pricing</a><a href="/about">About</a><a href="/features">Features</a><a href="/solutions">Solutions</a><a href="https://linkedin.com/company/acme">LinkedIn</a>'));
    },
  });
  const result = await reader('example.com');
  assert.equal(result.name, 'Acme'); assert.equal(result.sources.length, 4);
  assert.deepEqual(result.sources.map(s => s.id), ['p1', 'p2', 'p3', 'p4']);
  assert.equal(result.sources[0].retrievedAt, '2026-12-06T00:00:00.000Z');
  assert.deepEqual(calls, ['https://example.com/robots.txt', 'https://example.com/', 'https://example.com/pricing', 'https://example.com/about', 'https://example.com/features']);
  assert.deepEqual(result.socialLinks, ['https://linkedin.com/company/acme']);
});

test('mixed public/private DNS responses fail before any network request', async () => {
  let requested = false;
  const reader = createWebsiteReader({ resolve: async () => [ip, { address: '127.0.0.1', family: 4 }], request: async () => { requested = true; return response(html()); } });
  await assert.rejects(reader('example.com'), /Only public websites/);
  assert.equal(requested, false);
});

test('each request resolves and pins its own address; rebinding fails closed', async () => {
  const calls: string[] = []; let resolutions = 0;
  const reader = createWebsiteReader({
    resolve: async () => ++resolutions === 1 ? [ip] : [{ address: '169.254.169.254', family: 4 }],
    request: async url => { calls.push(url.href); return response('', 404); },
  });
  await assert.rejects(reader('example.com'), /Only public websites/);
  assert.deepEqual(calls, ['https://example.com/robots.txt']);
});

test('redirects to internal addresses are refused before transport', async () => {
  const calls: string[] = [];
  const reader = createWebsiteReader({ resolve: async () => [ip], request: async url => {
    calls.push(url.href);
    return url.pathname === '/robots.txt' ? response('', 404) : response('', 302, { location: 'http://169.254.169.254/latest/meta-data/' });
  } });
  await assert.rejects(reader('example.com'), /Only public websites/);
  assert.equal(calls.length, 2);
});

test('robots prevents a page request and partial-page failure does not invent a source', async () => {
  const calls: string[] = [];
  const reader = createWebsiteReader({ resolve: async () => [ip], request: async url => {
    calls.push(url.pathname);
    if (url.pathname === '/robots.txt') return response('User-agent: *\nDisallow: /pricing', 200, { 'content-type': 'text/plain' });
    if (url.pathname === '/about') return response('', 503);
    return response(html('<a href="/pricing">Pricing</a><a href="/about">About</a>'));
  } });
  const result = await reader('example.com');
  assert.equal(result.sources.length, 1); assert.equal(result.warnings.length, 2);
  assert.deepEqual(calls, ['/robots.txt', '/', '/about']);
});

test('linked-page external redirects are not followed', async () => {
  const calls: string[] = [];
  const reader = createWebsiteReader({ resolve: async () => [ip], request: async url => {
    calls.push(url.href);
    if (url.pathname === '/robots.txt') return response('', 404);
    if (url.pathname === '/pricing') return response('', 302, { location: 'https://other.example/pricing' });
    return response(html('<a href="/pricing">Pricing</a>'));
  } });
  const result = await reader('example.com');
  assert.equal(result.sources.length, 1); assert.equal(result.warnings.length, 1);
  assert.equal(calls.some(url => url.includes('other.example')), false);
});

test('unsupported, oversized, empty and challenge pages produce failures rather than context', async () => {
  for (const result of [response('x'.repeat(2 * 1024 * 1024 + 1)), response('PDF bytes', 200, { 'content-type': 'application/pdf' }), response('<html><title>Empty</title></html>'), response(html('', 'Just a moment…')), response('', 403)]) {
    const reader = createWebsiteReader({ resolve: async () => [ip], request: async url => url.pathname === '/robots.txt' ? response('', 404) : result });
    await assert.rejects(reader('example.com'));
  }
});

test('homepage redirects remain bounded and re-check the new origin robots policy', async () => {
  const calls: string[] = [];
  const reader = createWebsiteReader({ resolve: async () => [ip], request: async url => {
    calls.push(url.href);
    if (url.href === 'https://www.example.com/robots.txt') return response('User-agent: *\nDisallow: /', 200, { 'content-type': 'text/plain' });
    if (url.pathname === '/robots.txt') return response('', 404);
    return response('', 301, { location: 'https://www.example.com/' });
  } });
  await assert.rejects(reader('example.com'), /does not allow automated reading/);
  assert.deepEqual(calls, ['https://example.com/robots.txt', 'https://example.com/', 'https://www.example.com/robots.txt']);
});
