import { lookup } from 'node:dns/promises';
import http from 'node:http';
import https from 'node:https';
import { isIP } from 'node:net';
import { createBrotliDecompress, createGunzip, createInflate } from 'node:zlib';
import type { Readable } from 'node:stream';
import * as cheerio from 'cheerio';
import ipaddr from 'ipaddr.js';
import type { CrawlResult, WebsiteSource } from './types';

const MAX_BYTES = 2 * 1024 * 1024;
const MAX_TEXT = 12000;
const USER_AGENT = 'StuffBot/1.0 (+https://stuff.marketing/about/)';
const BLOCKED_NAMES = /(?:^|\.)(?:localhost|local|localdomain|internal|intranet|lan|home|home\.arpa|onion|test|invalid)$/i;
const SOCIAL_HOSTS = /(?:^|\.)(?:linkedin\.com|twitter\.com|x\.com|instagram\.com|facebook\.com|youtube\.com|tiktok\.com)$/i;

export class WebsiteReadError extends Error {
  constructor(message: string) { super(message); this.name = 'WebsiteReadError'; }
}

export function isPublicAddress(address: string): boolean {
  try {
    const parsed = ipaddr.parse(address);
    // IPv6 outside 2000::/3 is not globally routable unicast, even when a
    // library does not give the range a more specific reserved-range name.
    return parsed.range() === 'unicast' && (parsed.kind() === 'ipv4' || (parsed.toByteArray()[0] & 0xe0) === 0x20);
  } catch { return false; }
}

/** Validation is repeated for every redirect, including its resolved addresses. */
export function normalizeWebsiteUrl(input: string): string {
  if (typeof input !== 'string' || !input.trim() || input.length > 2048) throw new WebsiteReadError('Enter a public website URL.');
  const raw = input.trim();
  if (/^[a-z][a-z\d+.-]*:/i.test(raw) && !/^https?:\/\//i.test(raw)) throw new WebsiteReadError('Use an http or https website URL.');
  let url: URL;
  try { url = new URL(/^https?:\/\//i.test(raw) ? raw : `https://${raw}`); } catch { throw new WebsiteReadError('Enter a valid website URL, such as example.com.'); }
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.port) throw new WebsiteReadError('Use a public website without a login or custom port.');
  const host = url.hostname.replace(/^\[|\]$/g, '').replace(/\.$/, '').toLowerCase();
  if (!host || BLOCKED_NAMES.test(host) || (!host.includes('.') && !isIP(host)) || (isIP(host) && !isPublicAddress(host))) throw new WebsiteReadError('Only public websites can be studied.');
  if (!isIP(host) && !/^[a-z\d](?:[a-z\d.-]*[a-z\d])?$/i.test(host)) throw new WebsiteReadError('Enter a valid public website hostname.');
  if (!isIP(host)) url.hostname = host;
  url.hash = '';
  return url.href;
}

type Address = { address: string; family: number };
type ResponseText = { status: number; headers: Record<string, string | undefined>; body: string };
type Resolver = (hostname: string) => Promise<Address[]>;
type Transport = (url: URL, address: Address, signal: AbortSignal) => Promise<ResponseText>;
type Dependencies = { resolve?: Resolver; request?: Transport; now?: () => Date };

async function nativeRequest(url: URL, address: Address, signal: AbortSignal): Promise<ResponseText> {
  return new Promise((resolve, reject) => {
    let finished = false;
    let body: Readable | undefined;
    const fail = (error: Error) => { if (!finished) { finished = true; reject(error); } };
    const pinnedLookup: http.RequestOptions['lookup'] = (_hostname, options, callback) => {
      // Node may request all candidates for auto-family selection. Supply only
      // the already-validated address; there is no second system DNS lookup.
      if (options.all) callback(null, [address]);
      else callback(null, address.address, address.family);
    };
    const req = (url.protocol === 'https:' ? https : http).request(url, {
      method: 'GET', signal, agent: false, lookup: pinnedLookup,
      headers: { 'User-Agent': USER_AGENT, Accept: 'text/html,application/xhtml+xml,text/plain;q=0.5', 'Accept-Encoding': 'gzip, deflate, br', Connection: 'close' },
    }, response => {
      const headers: ResponseText['headers'] = {};
      for (const [key, value] of Object.entries(response.headers)) headers[key.toLowerCase()] = Array.isArray(value) ? value.join(', ') : value;
      const status = response.statusCode ?? 0;
      // Redirect/error bodies are irrelevant; never consume an unbounded body.
      if (status < 200 || status >= 300) { response.destroy(); finished = true; resolve({ status, headers, body: '' }); return; }
      if (Number(headers['content-length']) > MAX_BYTES) { response.destroy(); fail(new WebsiteReadError('This page is too large to study. Try a smaller public page.')); return; }
      let wireBytes = 0;
      response.on('data', (chunk: Buffer) => {
        wireBytes += chunk.length;
        if (wireBytes > MAX_BYTES) { response.destroy(); body?.destroy(); req.destroy(); fail(new WebsiteReadError('This page is too large to study. Try a smaller public page.')); }
      });
      const encoding = headers['content-encoding']?.toLowerCase();
      body = encoding === 'gzip' ? response.pipe(createGunzip()) : encoding === 'deflate' ? response.pipe(createInflate()) : encoding === 'br' ? response.pipe(createBrotliDecompress()) : response;
      if (encoding && !['gzip', 'deflate', 'br', 'identity'].includes(encoding)) { response.destroy(); fail(new WebsiteReadError('The website uses an unsupported page format.')); return; }
      const chunks: Buffer[] = []; let bytes = 0;
      body.on('data', (chunk: Buffer) => {
        bytes += chunk.length;
        if (bytes > MAX_BYTES) { body?.destroy(); response.destroy(); req.destroy(); fail(new WebsiteReadError('This page is too large to study. Try a smaller public page.')); }
        else chunks.push(chunk);
      });
      body.on('error', fail);
      response.on('error', fail);
      body.on('end', () => { if (!finished) { finished = true; resolve({ status, headers, body: Buffer.concat(chunks).toString('utf8') }); } });
    });
    req.on('error', error => { body?.destroy(); fail(error); });
    req.end();
  });
}

// Greedy wildcard matching avoids constructing an attacker-controlled regex.
function robotPathMatches(rule: string, path: string): boolean {
  const pattern = rule.endsWith('$') ? rule.slice(0, -1) : rule + '*';
  let cursor = 0; let token = 0; let star = -1; let retry = 0;
  while (cursor < path.length) {
    if (pattern[token] === path[cursor]) { cursor++; token++; }
    else if (pattern[token] === '*') { star = token++; retry = cursor; }
    else if (star >= 0) { token = star + 1; cursor = ++retry; }
    else return false;
  }
  while (pattern[token] === '*') token++;
  return token === pattern.length;
}

/** Robots rules for StuffBot, falling back to *. Longest match wins; allow wins ties. */
export function robotsAllows(text: string, path: string): boolean {
  const groups: { agents: string[]; rules: { allow: boolean; path: string }[] }[] = [];
  let current = { agents: [] as string[], rules: [] as { allow: boolean; path: string }[] };
  let hasRules = false;
  for (const original of text.slice(0, 512000).split(/\r?\n/)) {
    const line = original.replace(/#.*$/, '').trim();
    const separator = line.indexOf(':'); if (separator < 0) continue;
    const key = line.slice(0, separator).trim().toLowerCase(); const value = line.slice(separator + 1).trim();
    if (key === 'user-agent') {
      if (hasRules) { groups.push(current); current = { agents: [], rules: [] }; hasRules = false; }
      current.agents.push(value.toLowerCase());
    } else if ((key === 'allow' || key === 'disallow') && current.agents.length) {
      hasRules = true; if (value) current.rules.push({ allow: key === 'allow', path: value });
    }
  }
  groups.push(current);
  const specificity = (agents: string[]) => Math.max(0, ...agents.filter(a => a !== '*' && 'stuffbot'.startsWith(a)).map(a => a.length));
  const specificLength = Math.max(0, ...groups.map(g => specificity(g.agents)));
  const applicable = specificLength ? groups.filter(g => specificity(g.agents) === specificLength) : groups.filter(g => g.agents.includes('*'));
  let longest = -1; let allow = true;
  for (const rule of applicable.flatMap(g => g.rules)) {
    if (robotPathMatches(rule.path, path)) {
      const length = rule.path.replace(/[*$]/g, '').length;
      if (length > longest || (length === longest && rule.allow)) { longest = length; allow = rule.allow; }
    }
  }
  return allow;
}

function clean(value: string, max = MAX_TEXT): string { return value.replace(/\s+/g, ' ').trim().slice(0, max); }

type Extracted = { source: Omit<WebsiteSource, 'id' | 'retrievedAt'>; siteName: string; candidates: string[]; socialLinks: string[] };
export function extractWebsitePage(html: string, pageUrl: string): Extracted {
  const $ = cheerio.load(html);
  const title = clean($('title').first().text(), 200);
  const description = clean($('meta[name="description"]').attr('content') ?? $('meta[property="og:description"]').attr('content') ?? '', 600);
  const siteName = clean($('meta[property="og:site_name"]').attr('content') ?? '', 100);
  const links: { url: string; label: string }[] = [];
  $('a[href]').each((index, element) => {
    if (index >= 1200) return false;
    try {
      const link = new URL($(element).attr('href')!, pageUrl);
      if (!['http:', 'https:'].includes(link.protocol) || link.username || link.password) return;
      link.hash = '';
      links.push({ url: link.href, label: clean($(element).text(), 100) });
    } catch { /* Bad links are not content. */ }
  });
  const socialLinks = [...new Set(links.filter(l => SOCIAL_HOSTS.test(new URL(l.url).hostname)).map(l => l.url))].slice(0, 8);
  $('script,style,noscript,template,svg,iframe,form,nav,footer,[hidden],[aria-hidden="true"],[role="navigation"],[style*="display:none"],[style*="display: none"]').remove();
  const headings = [...new Set($('h1,h2,h3').toArray().map(el => clean($(el).text(), 180)).filter(Boolean))].slice(0, 24);
  const main = $('main').first();
  const root = main.length && clean(main.text()).length > 200 ? main : $('body');
  root.find('p,li,div,section,article,h1,h2,h3,h4,tr,br').after('\n');
  const text = root.text().split(/\n+/).map(line => clean(line, 1500)).filter(Boolean).join('\n').slice(0, MAX_TEXT);
  const origin = new URL(pageUrl).origin;
  const priority = (link: { url: string; label: string }) => {
    const path = new URL(link.url).pathname.toLowerCase(); const label = link.label.toLowerCase();
    if (/\b(logout|login|signin|signup|checkout|cart|account|unsubscribe|delete)\b/.test(path)) return 0;
    if (/(^|\/)(pricing|plans)(\/|$)/.test(path)) return 100;
    if (/(^|\/)(about|about-us|company)(\/|$)/.test(path)) return 90;
    if (/(^|\/)(product|products|features|solutions|use-cases)(\/|$)/.test(path)) return 80;
    if (/pricing|our product|features|about us|what we do|who we help/.test(label)) return 60;
    return 0;
  };
  const candidates = [...new Set(links.filter(l => new URL(l.url).origin === origin && l.url !== pageUrl && !new URL(l.url).search && priority(l) > 0).sort((a, b) => priority(b) - priority(a)).map(l => l.url))].slice(0, 12);
  return { source: { url: pageUrl, title, description, headings, text }, siteName, candidates, socialLinks };
}

/** Dependencies are supplied only by server tests; request input cannot alter them. */
export function createWebsiteReader(dependencies: Dependencies = {}): (input: string) => Promise<CrawlResult> {
  const resolve = dependencies.resolve ?? (hostname => lookup(hostname, { all: true, verbatim: true }));
  const request = dependencies.request ?? nativeRequest;
  const now = dependencies.now ?? (() => new Date());
  return async function read(input: string): Promise<CrawlResult> {
    const entered = normalizeWebsiteUrl(input);
    const deadline = Date.now() + 24000;
    const warnings: string[] = [];
    const robots = new Map<string, Promise<string>>();

    async function fetchOne(url: URL): Promise<ResponseText> {
      const remaining = deadline - Date.now();
      if (remaining <= 0) throw new WebsiteReadError('The website took too long to respond. Try again.');
      const controller = new AbortController();
      let timer: ReturnType<typeof setTimeout>;
      const timeout = new Promise<never>((_resolve, reject) => { timer = setTimeout(() => { controller.abort(); reject(new WebsiteReadError('The website took too long to respond. Try again.')); }, Math.min(8000, remaining)); });
      try {
        return await Promise.race([timeout, (async () => {
          const hostname = url.hostname.replace(/^\[|\]$/g, '');
          const addresses = isIP(hostname) ? [{ address: hostname, family: isIP(hostname) }] : await resolve(hostname);
          if (!addresses.length || addresses.some(a => !isPublicAddress(a.address))) throw new WebsiteReadError('Only public websites can be studied.');
          if (controller.signal.aborted) throw new WebsiteReadError('The website took too long to respond. Try again.');
          const response = await request(url, addresses.find(a => a.family === 4) ?? addresses[0], controller.signal);
          if (Buffer.byteLength(response.body) > MAX_BYTES) throw new WebsiteReadError('This page is too large to study. Try a smaller public page.');
          return response;
        })()]);
      } catch (error) {
        if (error instanceof WebsiteReadError) throw error;
        throw new WebsiteReadError('We couldn’t reach that website. Check the address or try again.');
      } finally { clearTimeout(timer!); controller.abort(); }
    }

    async function fetchWithRedirects(inputUrl: string, checkRobots: boolean, requiredOrigin?: string): Promise<{ response: ResponseText; url: string }> {
      let url = new URL(normalizeWebsiteUrl(inputUrl));
      for (let hop = 0; hop <= 3; hop++) {
        if (requiredOrigin && url.origin !== requiredOrigin) throw new WebsiteReadError('A linked page moved to another website.');
        if (checkRobots && !robotsAllows(await getRobots(url.origin), url.pathname + url.search)) throw new WebsiteReadError('This website does not allow automated reading of that page.');
        const response = await fetchOne(url);
        if ([301, 302, 303, 307, 308].includes(response.status)) {
          if (!response.headers.location || hop === 3) throw new WebsiteReadError('The website redirects too many times. Try its final address.');
          url = new URL(normalizeWebsiteUrl(new URL(response.headers.location, url).href));
        } else return { response, url: url.href };
      }
      throw new WebsiteReadError('The website could not be read.');
    }

    function getRobots(origin: string): Promise<string> {
      if (!robots.has(origin)) robots.set(origin, (async () => {
        const { response } = await fetchWithRedirects(`${origin}/robots.txt`, false);
        if (response.status >= 500 || [401, 403, 429].includes(response.status)) throw new WebsiteReadError('The website is blocking automated reading right now. Try again later.');
        return response.status >= 200 && response.status < 300 ? response.body : '';
      })());
      return robots.get(origin)!;
    }

    async function page(url: string, requiredOrigin?: string): Promise<Extracted> {
      const fetched = await fetchWithRedirects(url, true, requiredOrigin);
      if ([401, 403, 429].includes(fetched.response.status)) throw new WebsiteReadError('The website is blocking automated reading. Try another public page.');
      if (fetched.response.status < 200 || fetched.response.status >= 300) throw new WebsiteReadError('That page could not be read. Check the website address.');
      if (!/^text\/html\b|^application\/xhtml\+xml\b/i.test(fetched.response.headers['content-type'] ?? '')) throw new WebsiteReadError('Use a public webpage, rather than a file or download.');
      const extracted = extractWebsitePage(fetched.response.body, fetched.url);
      if (extracted.source.text.length < 120 || /just a moment|access denied|verify you are human|checking your browser/i.test(extracted.source.title)) throw new WebsiteReadError('This page needs a browser or sign-in to show its content. Try another public page.');
      return extracted;
    }

    const home = await page(entered);
    const sources: WebsiteSource[] = [{ ...home.source, id: 'p1', retrievedAt: now().toISOString() }];
    const visited = new Set([home.source.url]);
    const socialLinks = new Set(home.socialLinks);
    for (const target of home.candidates.slice(0, 3)) {
      if (Date.now() >= deadline - 1000) { warnings.push('Some linked pages took too long to read. The saved brief uses the pages listed below.'); break; }
      try {
        const extracted = await page(target, new URL(home.source.url).origin);
        if (new URL(extracted.source.url).origin !== new URL(home.source.url).origin || visited.has(extracted.source.url)) continue;
        visited.add(extracted.source.url);
        sources.push({ ...extracted.source, id: `p${sources.length + 1}`, retrievedAt: now().toISOString() });
        extracted.socialLinks.forEach(link => socialLinks.add(link));
      } catch { warnings.push(`Could not read ${new URL(target).pathname}; the saved brief uses the other listed pages.`); }
    }
    const name = home.siteName || clean(home.source.title.split(/\s[|–—]\s/)[0], 100) || new URL(home.source.url).hostname;
    return { website: home.source.url, name, sources, socialLinks: [...socialLinks].slice(0, 8), warnings };
  };
}

export const crawlWebsite = createWebsiteReader();
