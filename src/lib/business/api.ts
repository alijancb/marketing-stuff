import { randomBytes } from 'node:crypto';
import type { APIContext, APIRoute } from 'astro';
import { BusinessStore, BusinessStoreError } from './store';
import { WebsiteReadError } from './crawl';
import type { BusinessResearch } from './types';

const COOKIE = 'stuff_business_owner';
const MAX_BODY = 32 * 1024;
class ApiError extends Error {
  constructor(message: string, readonly status: number) { super(message); }
}

/** Per-process quotas deliberately bound the single-instance MVP's research spend. */
export class ResearchLimiter {
  private owners = new Map<string, number[]>();
  private running = new Set<string>();
  private global: number[] = [];
  constructor(private readonly now = Date.now) {}
  begin(owner: string): () => void {
    const now = this.now();
    this.global = this.global.filter(t => now - t < 3_600_000);
    for (const [key, times] of this.owners) {
      const recent = times.filter(t => now - t < 600_000);
      if (recent.length) this.owners.set(key, recent); else this.owners.delete(key);
    }
    const recent = this.owners.get(owner) ?? [];
    if (this.running.has(owner)) throw new ApiError('This browser already has a website being read. Wait for it to finish.', 409);
    if (recent.length >= 3) throw new ApiError('You have studied three websites recently. Please try again in 10 minutes.', 429);
    if (this.running.size >= 2) throw new ApiError('Stuff is reading other websites. Please try again in a minute.', 429);
    if (this.global.length >= 20) throw new ApiError('Research is at its hourly limit. Please try again later.', 429);
    this.owners.set(owner, [...recent, now]); this.global.push(now); this.running.add(owner);
    return () => { this.running.delete(owner); };
  }
}

function json(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), { status, headers: {
    'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store, private',
    'X-Content-Type-Options': 'nosniff', ...(status === 429 ? { 'Retry-After': '60' } : {}),
  } });
}

function owner(context: APIContext): string {
  const saved = context.cookies.get(COOKIE)?.value;
  if (saved && /^[a-f0-9]{64}$/.test(saved)) return saved;
  const value = randomBytes(32).toString('hex');
  context.cookies.set(COOKIE, value, { path: '/', httpOnly: true, sameSite: 'strict',
    secure: new URL(context.request.url).protocol === 'https:', maxAge: 31_536_000 });
  return value;
}

async function body(context: APIContext): Promise<Record<string, unknown>> {
  const request = context.request;
  if (request.headers.get('origin') !== new URL(request.url).origin) throw new ApiError('Open Stuff in this browser before making changes.', 403);
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get('content-type') ?? '')) throw new ApiError('Send a JSON request.', 415);
  if (Number(request.headers.get('content-length') ?? 0) > MAX_BODY) throw new ApiError('That request is too large.', 413);
  if (!request.body) throw new ApiError('The request is empty.', 400);
  const reader = request.body.getReader();
  const chunks: Uint8Array[] = [];
  let size = 0;
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeout = new Promise<never>((_, reject) => { timer = setTimeout(() => reject(new ApiError('The request took too long. Try again.', 408)), 5000); });
  try {
    while (true) {
      const { done, value } = await Promise.race([reader.read(), timeout]);
      if (done) break;
      size += value.byteLength;
      if (size > MAX_BODY) throw new ApiError('That request is too large.', 413);
      chunks.push(value);
    }
    const value = JSON.parse(Buffer.concat(chunks).toString('utf8'));
    if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Invalid object');
    return value;
  } catch (error) {
    void reader.cancel().catch(() => {});
    if (error instanceof ApiError) throw error;
    throw new ApiError('The request could not be read. Please try again.', 400);
  } finally { clearTimeout(timer); reader.releaseLock(); }
}

function failure(error: unknown): Response {
  if (error instanceof ApiError || error instanceof BusinessStoreError) return json({ error: error.message }, error.status);
  if (error instanceof WebsiteReadError) return json({ error: `${error.message} Your saved context is unchanged.` }, 422);
  return json({ error: 'Could not study that website. Check the address, or try another public website. Your saved context is unchanged.' }, 422);
}

export function createBusinessHandlers(options: {
  store?: BusinessStore;
  research: (url: string) => Promise<BusinessResearch>;
  limiter?: ResearchLimiter;
}) {
  const store = options.store ?? new BusinessStore();
  const limiter = options.limiter ?? new ResearchLimiter();
  const GET: APIRoute = async context => {
    try { return json({ businesses: await store.list(owner(context)) }); }
    catch (error) { return failure(error); }
  };
  const POST: APIRoute = async context => {
    let release: (() => void) | undefined;
    try {
      const data = await body(context);
      if (typeof data.url !== 'string' || !data.url.trim() || data.url.length > 2048) throw new ApiError('Enter a website address.', 400);
      if (data.businessId !== undefined && (typeof data.businessId !== 'string' || !data.businessId)) throw new ApiError('Choose a saved business to refresh.', 400);
      const expectedBusinessId = typeof data.businessId === 'string' ? data.businessId : undefined;
      const key = owner(context);
      // Read first: a damaged/unwritable existing record must not be silently replaced.
      const saved = await store.list(key);
      if (expectedBusinessId && !saved.some(business => business.id === expectedBusinessId)) throw new ApiError('Business not found. Reload your saved businesses before continuing.', 404);
      release = limiter.begin(key);
      const research = await options.research(data.url.trim());
      const business = await store.save(key, research, expectedBusinessId);
      return json({ business }, 201);
    } catch (error) { return failure(error); }
    finally { release?.(); }
  };
  const PATCH: APIRoute = async context => {
    try {
      const data = await body(context);
      if (typeof data.notes !== 'string' || typeof data.revision !== 'number') throw new ApiError('Send your correction and its current revision.', 400);
      return json({ business: await store.updateNotes(owner(context), context.params.id ?? '', data.notes, data.revision) });
    } catch (error) { return failure(error); }
  };
  const DELETE: APIRoute = async context => {
    try {
      await body(context);
      await store.remove(owner(context), context.params.id ?? '');
      return json({ deleted: true });
    } catch (error) { return failure(error); }
  };
  return { GET, POST, PATCH, DELETE };
}

export const businessHandlers = createBusinessHandlers({ research: async url => (await import('./research')).studyBusiness(url) });
