import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readdir, readFile, writeFile, stat, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import type { APIContext } from 'astro';
import { BusinessStore, BusinessStoreError } from '../src/lib/business/store';
import { createBusinessHandlers, ResearchLimiter } from '../src/lib/business/api';
import type { BusinessResearch } from '../src/lib/business/types';

const alice = 'a'.repeat(64), bob = 'b'.repeat(64);
const sample = (website = 'https://example.com/'): BusinessResearch => ({
  website, name: 'Example', method: 'website',
  facts: [{ key: 'summary', label: 'What it does', value: 'Makes useful forms.', kind: 'observed', evidence: [{ sourceId: 'p1', quote: 'Makes useful forms.' }] }],
  sources: [{ id: 'p1', url: website, title: 'Example', description: 'Makes useful forms.', headings: ['Forms'], text: 'Makes useful forms.', retrievedAt: '2026-12-06T00:00:00Z' }],
  socialLinks: [], warnings: [],
});
async function fixture() {
  const dir = await mkdtemp(path.join(os.tmpdir(), 'stuff-business-store-'));
  return { dir, store: new BusinessStore(dir), cleanup: () => rm(dir, { recursive: true, force: true }) };
}

test('saved context survives a new store instance, with private files and separate browser ownership', async () => {
  const f = await fixture();
  try {
    const saved = await f.store.save(alice, sample());
    const restarted = new BusinessStore(f.dir);
    assert.deepEqual(await restarted.list(alice), [saved]);
    assert.deepEqual(await restarted.list(bob), []);
    const files = await readdir(f.dir);
    assert.equal(files.length, 1);
    assert.notEqual(files[0], `${alice}.json`);
    assert.equal((await stat(path.join(f.dir, files[0]))).mode & 0o777, 0o600);
    await assert.rejects(restarted.updateNotes(bob, saved.id, 'stolen', saved.revision), (e: unknown) => e instanceof BusinessStoreError && e.status === 404);
    await assert.rejects(restarted.remove(bob, saved.id), (e: unknown) => e instanceof BusinessStoreError && e.status === 404);
  } finally { await f.cleanup(); }
});

test('refresh retains corrections and identity across canonical redirects; stale revisions cannot overwrite them', async () => {
  const f = await fixture();
  try {
    const first = await f.store.save(alice, sample('http://www.example.com/start'));
    const edited = await f.store.updateNotes(alice, first.id, 'We serve agencies, not consumers.', first.revision);
    const refreshed = await f.store.save(alice, { ...sample(), name: 'Updated Example' });
    assert.equal(refreshed.id, first.id);
    assert.equal(refreshed.createdAt, first.createdAt);
    assert.equal(refreshed.notes, edited.notes);
    assert.equal(refreshed.notesUpdatedAt, edited.notesUpdatedAt);
    assert.equal(refreshed.revision, 3);
    await assert.rejects(f.store.updateNotes(alice, first.id, 'stale', 1), (e: unknown) => e instanceof BusinessStoreError && e.status === 409);
    assert.equal((await f.store.list(alice))[0].notes, edited.notes);
  } finally { await f.cleanup(); }
});

test('concurrent writes merge, unsafe owners and IDs never select another file, deletion is scoped', async () => {
  const f = await fixture();
  try {
    const [one, two] = await Promise.all([f.store.save(alice, sample()), new BusinessStore(f.dir).save(alice, sample('https://second.example/'))]);
    assert.equal((await f.store.list(alice)).length, 2);
    await assert.rejects(f.store.list('../../etc/passwd'));
    await assert.rejects(f.store.updateNotes(alice, '../other.json', 'bad', 1));
    await assert.rejects(f.store.remove(alice, '../../other'));
    await f.store.remove(alice, one.id);
    assert.equal((await f.store.list(alice))[0].id, two.id);
  } finally { await f.cleanup(); }
});

test('damaged saved files are not treated as empty or silently overwritten', async () => {
  const f = await fixture();
  try {
    await f.store.save(alice, sample());
    const file = path.join(f.dir, (await readdir(f.dir))[0]);
    await writeFile(file, '{broken');
    await assert.rejects(f.store.save(alice, sample('https://other.example/')), /has not been replaced/);
    assert.equal(await readFile(file, 'utf8'), '{broken');
  } finally { await f.cleanup(); }
});

test('record limit refuses the eleventh new business while allowing refresh', async () => {
  const f = await fixture();
  try {
    for (let i = 0; i < 10; i++) await f.store.save(alice, sample(`https://site${i}.example/`));
    await assert.rejects(f.store.save(alice, sample('https://eleventh.example/')), (e: unknown) => e instanceof BusinessStoreError && e.status === 409);
    await f.store.save(alice, sample('https://site0.example/'));
    assert.equal((await f.store.list(alice)).length, 10);
  } finally { await f.cleanup(); }
});

function browser(owner?: string) {
  const jar = new Map<string, string>();
  if (owner) jar.set('stuff_business_owner', owner);
  const options: Record<string, unknown>[] = [];
  return {
    jar, options,
    context(method: string, data?: unknown, id?: string, extra?: Record<string, string>) {
      const url = `https://stuff.test/api/businesses/${id ? id + '/' : ''}`;
      return {
        request: new Request(url, { method, headers: { origin: 'https://stuff.test', 'content-type': 'application/json', ...extra }, ...(method !== 'GET' ? { body: typeof data === 'string' ? data : JSON.stringify(data ?? {}) } : {}) }),
        params: { id },
        cookies: { get: (name: string) => jar.has(name) ? { value: jar.get(name) } : undefined,
          set: (name: string, value: string, settings: Record<string, unknown>) => { jar.set(name, value); options.push(settings); } },
      } as unknown as APIContext;
    },
  };
}

test('API sets a private cookie, persists only completed research, and restores notes after restart', async () => {
  const f = await fixture();
  try {
    const visitor = browser();
    let shouldFail = false;
    const handlers = createBusinessHandlers({ store: f.store, research: async () => { if (shouldFail) throw new Error('secret provider internals'); return sample(); } });
    const empty = await handlers.GET(visitor.context('GET'));
    assert.deepEqual(await empty.json(), { businesses: [] });
    assert.match(visitor.jar.get('stuff_business_owner') ?? '', /^[a-f0-9]{64}$/);
    assert.deepEqual(visitor.options[0], { path: '/', httpOnly: true, sameSite: 'strict', secure: true, maxAge: 31536000 });
    const result = await handlers.POST(visitor.context('POST', { url: 'example.com' }));
    assert.equal(result.status, 201);
    assert.match(result.headers.get('cache-control') ?? '', /no-store/);
    const { business } = await result.json();
    const changed = await handlers.PATCH(visitor.context('PATCH', { notes: 'Only agencies.', revision: business.revision }, business.id));
    assert.equal(changed.status, 200);
    shouldFail = true;
    const failed = await handlers.POST(visitor.context('POST', { url: 'example.com' }));
    assert.equal(failed.status, 422);
    assert.doesNotMatch(await failed.text(), /secret provider/);
    const restarted = createBusinessHandlers({ store: new BusinessStore(f.dir), research: async () => sample() });
    const restored = await (await restarted.GET(visitor.context('GET'))).json();
    assert.equal(restored.businesses[0].notes, 'Only agencies.');
    assert.equal(restored.businesses[0].revision, 2);
    const deleted = await restarted.DELETE(visitor.context('DELETE', {}, business.id));
    assert.equal(deleted.status, 200);
    assert.deepEqual(await (await restarted.GET(visitor.context('GET'))).json(), { businesses: [] });
  } finally { await f.cleanup(); }
});

test('API refuses cross-origin, oversized and non-JSON bodies before doing research', async () => {
  const f = await fixture();
  try {
    let calls = 0;
    const h = createBusinessHandlers({ store: f.store, research: async () => { calls++; return sample(); } });
    const visitor = browser(alice);
    assert.equal((await h.POST(visitor.context('POST', { url: 'example.com' }, undefined, { origin: 'https://evil.test' }))).status, 403);
    assert.equal((await h.POST(visitor.context('POST', { url: 'example.com' }, undefined, { 'content-type': 'text/plain' }))).status, 415);
    assert.equal((await h.POST(visitor.context('POST', { url: 'x'.repeat(33 * 1024) }))).status, 413);
    assert.equal((await h.POST(visitor.context('POST', '{not-json'))).status, 400);
    assert.equal(calls, 0);
  } finally { await f.cleanup(); }
});

test('research limits bound owner retries, global concurrency and hourly attempts', () => {
  let time = 100;
  const limiter = new ResearchLimiter(() => time);
  const release = limiter.begin(alice);
  assert.throws(() => limiter.begin(alice), /already/);
  const release2 = limiter.begin(bob);
  assert.throws(() => limiter.begin('third'), /other websites/);
  release(); release2();
  limiter.begin(alice)(); limiter.begin(alice)();
  assert.throws(() => limiter.begin(alice), /three websites/);
  for (let i = 0; i < 16; i++) limiter.begin(`person${i}`)();
  assert.throws(() => limiter.begin('limit'), /hourly limit/);
  time += 3_600_001;
  limiter.begin(alice)();
});

test('a failed durable write returns an error rather than a saved business', async () => {
  const f = await fixture();
  try {
    const existing = await f.store.save(alice, sample());
    class BrokenWriteStore extends BusinessStore {
      override async save(): Promise<never> { throw new BusinessStoreError('Context could not be saved. Please try again; your previous context is unchanged.'); }
    }
    const h = createBusinessHandlers({ store: new BrokenWriteStore(f.dir), research: async () => ({ ...sample(), name: 'Changed' }) });
    const response = await h.POST(browser(alice).context('POST', { url: 'example.com' }));
    assert.equal(response.status, 503);
    const data = await response.json();
    assert.equal('business' in data, false);
    assert.deepEqual(await f.store.list(alice), [existing]);
  } finally { await f.cleanup(); }
});

test('another browser cannot patch or delete a known business ID through the API', async () => {
  const f = await fixture();
  try {
    const record = await f.store.save(alice, sample());
    const h = createBusinessHandlers({ store: f.store, research: async () => sample() });
    const other = browser(bob);
    assert.equal((await h.PATCH(other.context('PATCH', { notes: 'overwrite', revision: 1 }, record.id))).status, 404);
    assert.equal((await h.DELETE(other.context('DELETE', {}, record.id))).status, 404);
    assert.deepEqual(await f.store.list(alice), [record]);
  } finally { await f.cleanup(); }
});

test('refresh verifies browser ownership before doing research', async () => {
  const f = await fixture();
  try {
    const record = await f.store.save(alice, sample());
    let calls = 0;
    const h = createBusinessHandlers({ store: f.store, research: async () => { calls++; return sample(); } });
    const response = await h.POST(browser(bob).context('POST', { url: 'example.com', businessId: record.id }));
    assert.equal(response.status, 404);
    assert.equal(calls, 0);
    assert.deepEqual(await f.store.list(alice), [record]);
    assert.deepEqual(await f.store.list(bob), []);
  } finally { await f.cleanup(); }
});

test('deleting during research prevents a refresh from recreating the forgotten business', { timeout: 5000 }, async () => {
  const f = await fixture();
  let continueResearch!: () => void;
  try {
    const record = await f.store.save(alice, sample());
    let markStarted!: () => void;
    const started = new Promise<void>(resolve => { markStarted = resolve; });
    const resume = new Promise<void>(resolve => { continueResearch = resolve; });
    const h = createBusinessHandlers({ store: f.store, research: async () => { markStarted(); await resume; return sample(); } });
    const visitor = browser(alice);
    const refresh = h.POST(visitor.context('POST', { url: 'example.com', businessId: record.id }));
    await started;
    assert.equal((await h.DELETE(visitor.context('DELETE', {}, record.id))).status, 200);
    continueResearch();
    const response = await refresh;
    assert.equal(response.status, 409);
    assert.match((await response.json()).error, /was removed/);
    assert.deepEqual(await f.store.list(alice), []);
    // An explicit new create remains allowed after the old refresh has failed.
    const recreated = await h.POST(visitor.context('POST', { url: 'example.com' }));
    assert.equal(recreated.status, 201);
    assert.notEqual((await recreated.json()).business.id, record.id);
  } finally { continueResearch?.(); await f.cleanup(); }
});

test('refresh keeps the latest correction saved in another tab while research was running', { timeout: 5000 }, async () => {
  const f = await fixture();
  let continueResearch!: () => void;
  try {
    const record = await f.store.save(alice, sample());
    let markStarted!: () => void;
    const started = new Promise<void>(resolve => { markStarted = resolve; });
    const resume = new Promise<void>(resolve => { continueResearch = resolve; });
    const h = createBusinessHandlers({ store: f.store, research: async () => { markStarted(); await resume; return sample('https://renamed.example/'); } });
    const visitor = browser(alice);
    const refresh = h.POST(visitor.context('POST', { url: 'example.com', businessId: record.id }));
    await started;
    const notes = '业'.repeat(4000);
    const correction = await h.PATCH(visitor.context('PATCH', { notes, revision: record.revision }, record.id));
    assert.equal(correction.status, 200);
    continueResearch();
    const response = await refresh;
    assert.equal(response.status, 201);
    const refreshed = (await response.json()).business;
    assert.equal(refreshed.id, record.id);
    assert.equal(refreshed.website, 'https://renamed.example/');
    assert.equal(refreshed.revision, 3);
    assert.equal(refreshed.notes, notes);
    assert.equal((await f.store.list(alice)).length, 1);
  } finally { continueResearch?.(); await f.cleanup(); }
});
