import { createHash, randomUUID } from 'node:crypto';
import { mkdir, readFile, rename, unlink, writeFile } from 'node:fs/promises';
import path from 'node:path';
import type { BusinessContext, BusinessResearch } from './types';

export class BusinessStoreError extends Error {
  constructor(message: string, readonly status = 503) { super(message); }
}

const locks = new Map<string, Promise<void>>();
const OWNER = /^[a-f0-9]{64}$/;
const ID = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/;
const MAX_FILE_BYTES = 2_000_000;
export const MAX_BUSINESSES = 10;

function identity(website: string): string {
  try { return new URL(website).hostname.toLowerCase().replace(/^www\./, ''); }
  catch { throw new BusinessStoreError('The website address is invalid.', 400); }
}

function validRecord(record: unknown): record is BusinessContext {
  if (!record || typeof record !== 'object') return false;
  const r = record as Partial<BusinessContext>;
  return typeof r.id === 'string' && ID.test(r.id)
    && typeof r.website === 'string' && /^https?:\/\//.test(r.website)
    && typeof r.name === 'string' && typeof r.createdAt === 'string' && typeof r.updatedAt === 'string'
    && Number.isSafeInteger(r.revision) && Number(r.revision) > 0
    && typeof r.notes === 'string' && r.notes.length <= 4000
    && Array.isArray(r.facts) && Array.isArray(r.sources) && Array.isArray(r.socialLinks)
    && Array.isArray(r.warnings) && ['website', 'ai'].includes(r.method ?? '');
}

/** A single Node instance with a durable disk. No client data is written into public/. */
export class BusinessStore {
  readonly directory: string;
  constructor(directory = process.env.STUFF_DATA_DIR || path.join(process.cwd(), '.stuff', 'web')) {
    this.directory = path.resolve(directory);
  }

  private file(owner: string): string {
    if (!OWNER.test(owner)) throw new BusinessStoreError('Your saved browser session is invalid. Reload this page.', 400);
    return path.join(this.directory, `${createHash('sha256').update(owner).digest('hex')}.json`);
  }

  private async serial<T>(owner: string, work: () => Promise<T>): Promise<T> {
    const key = this.file(owner);
    const previous = locks.get(key) ?? Promise.resolve();
    let release!: () => void;
    const current = new Promise<void>(resolve => { release = resolve; });
    locks.set(key, current);
    await previous;
    try { return await work(); }
    finally { release(); if (locks.get(key) === current) locks.delete(key); }
  }

  private async read(owner: string): Promise<BusinessContext[]> {
    try {
      const data = await readFile(this.file(owner), 'utf8');
      if (Buffer.byteLength(data) > MAX_FILE_BYTES) throw new Error('Oversized context');
      const value = JSON.parse(data) as { version?: unknown; businesses?: unknown };
      if (value.version !== 1 || !Array.isArray(value.businesses) || value.businesses.length > MAX_BUSINESSES || !value.businesses.every(validRecord)) throw new Error('Invalid context');
      return value.businesses;
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === 'ENOENT') return [];
      if (error instanceof BusinessStoreError) throw error;
      throw new BusinessStoreError('Saved context could not be read. It has not been replaced. Please try again.');
    }
  }

  private async write(owner: string, businesses: BusinessContext[]): Promise<void> {
    const target = this.file(owner);
    const temp = `${target}.${randomUUID()}.tmp`;
    const data = JSON.stringify({ version: 1, businesses });
    if (Buffer.byteLength(data) > MAX_FILE_BYTES) throw new BusinessStoreError('This context is too large to save. The previous version is unchanged.');
    try {
      await mkdir(this.directory, { recursive: true, mode: 0o700 });
      await writeFile(temp, data, { encoding: 'utf8', mode: 0o600, flag: 'wx' });
      await rename(temp, target);
    } catch {
      await unlink(temp).catch(() => {});
      throw new BusinessStoreError('Context could not be saved. Please try again; your previous context is unchanged.');
    }
  }

  async list(owner: string): Promise<BusinessContext[]> {
    return this.serial(owner, async () => (await this.read(owner)).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt)));
  }

  async save(owner: string, research: BusinessResearch, expectedBusinessId?: string): Promise<BusinessContext> {
    if (expectedBusinessId !== undefined && !ID.test(expectedBusinessId)) throw new BusinessStoreError('Business not found.', 404);
    return this.serial(owner, async () => {
      const all = await this.read(owner);
      const refreshed = expectedBusinessId ? all.find(business => business.id === expectedBusinessId) : undefined;
      // Research happens outside this lock. A successful delete in another tab
      // must not be undone by the eventual completion of an older refresh.
      if (expectedBusinessId && !refreshed) throw new BusinessStoreError('This business was removed while its website was being read. Reload your saved businesses before continuing.', 409);
      const matchingWebsite = all.find(business => identity(business.website) === identity(research.website));
      if (refreshed && matchingWebsite && matchingWebsite.id !== refreshed.id) throw new BusinessStoreError('This website is already saved as another business. Reload your saved businesses before continuing.', 409);
      const existing = refreshed ?? matchingWebsite;
      if (!existing && all.length >= MAX_BUSINESSES) throw new BusinessStoreError('You have 10 saved businesses. Remove one before adding another.', 409);
      const now = new Date().toISOString();
      const business: BusinessContext = {
        website: research.website, name: research.name, facts: research.facts, sources: research.sources,
        socialLinks: research.socialLinks, method: research.method, warnings: research.warnings,
        id: existing?.id ?? randomUUID(), createdAt: existing?.createdAt ?? now, updatedAt: now,
        revision: (existing?.revision ?? 0) + 1, notes: existing?.notes ?? '',
        ...(existing?.notesUpdatedAt ? { notesUpdatedAt: existing.notesUpdatedAt } : {}),
      };
      await this.write(owner, [business, ...all.filter(b => b.id !== business.id)]);
      return business;
    });
  }

  async updateNotes(owner: string, id: string, notes: string, revision: number): Promise<BusinessContext> {
    if (!ID.test(id)) throw new BusinessStoreError('Business not found.', 404);
    if (typeof notes !== 'string' || notes.length > 4000) throw new BusinessStoreError('Keep corrections within 4,000 characters.', 400);
    if (!Number.isSafeInteger(revision) || revision < 1) throw new BusinessStoreError('A current context revision is required.', 400);
    return this.serial(owner, async () => {
      const all = await this.read(owner);
      const business = all.find(b => b.id === id);
      if (!business) throw new BusinessStoreError('Business not found.', 404);
      if (business.revision !== revision) throw new BusinessStoreError('This context changed in another tab. Reload it before saving your correction.', 409);
      const now = new Date().toISOString();
      const changed = { ...business, notes, updatedAt: now, notesUpdatedAt: now, revision: business.revision + 1 };
      await this.write(owner, all.map(b => b.id === id ? changed : b));
      return changed;
    });
  }

  async remove(owner: string, id: string): Promise<void> {
    if (!ID.test(id)) throw new BusinessStoreError('Business not found.', 404);
    return this.serial(owner, async () => {
      const all = await this.read(owner);
      if (!all.some(b => b.id === id)) throw new BusinessStoreError('Business not found.', 404);
      await this.write(owner, all.filter(b => b.id !== id));
    });
  }
}
