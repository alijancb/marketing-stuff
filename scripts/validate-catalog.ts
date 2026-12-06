import { readFileSync, existsSync } from 'node:fs';
import { resolve, sep } from 'node:path';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import type { SkillRecord, Category } from '../src/types/catalog';

const root = resolve(import.meta.dirname, '..');
const read = (name: string) => JSON.parse(readFileSync(resolve(root, name), 'utf8'));
const catalog: SkillRecord[] = read('data/catalog.json');
const categories: Category[] = read('data/categories.json');
const manifest = read('data/import-manifest.json');
const ids = new Set(catalog.map(s => s.id));
const slugs = new Set(catalog.map(s => s.slug));
const categoryIds = new Set(categories.map(c => c.id));
const listingUrls = new Set<string>();
const errors: string[] = [];
const check = (condition: unknown, message: string) => { if (!condition) errors.push(message); };
const localFile = (value: string | null) => {
  if (!value || value.includes('\\')) return null;
  const file = resolve(root, value);
  return file.startsWith(resolve(root, 'data') + sep) && existsSync(file) ? file : null;
};
check(manifest.traversalComplete === true, 'Index traversal must be complete');
check(manifest.resolutionComplete === true, 'Source resolution must finish before a release build');
check(ids.size === catalog.length, 'Skill IDs must be unique');
check(slugs.size === catalog.length, 'Skill slugs must be unique');
check(catalog.length === manifest.includedCount, 'Canonical entry count must match catalog');
check(categories.length === 10 && categoryIds.size === 10, 'All ten category IDs must exist');
for (const skill of catalog) {
  const label = skill.slug;
  check(/^[a-z0-9-]+$/.test(skill.slug), `${label}: unsafe slug`);
  check(skill.categories.length > 0 && skill.categories.every(c => categoryIds.has(c)), `${label}: invalid categories`);
  check(new Set(skill.categories).size === skill.categories.length, `${label}: repeated categories`);
  check(skill.title.trim() && skill.summary.trim(), `${label}: missing visible metadata`);
  check(skill.sourceUrl?.startsWith('https://github.com/'), `${label}: unsupported source URL`);
  for (const url of skill.listingUrls) { check(!listingUrls.has(url), `${label}: duplicate provenance URL`); listingUrls.add(url); }
  if (skill.instructions.availability === 'included') {
    check(skill.license.redistribution === 'permitted', `${label}: content without reuse permission`);
    check(skill.license.noticePaths.length > 0, `${label}: missing license notice`);
    const file = localFile(skill.instructions.localPath);
    check(file, `${label}: missing or unsafe instructions path`);
    if (file) check(createHash('sha256').update(readFileSync(file)).digest('hex') === skill.instructions.contentHash, `${label}: instruction hash mismatch`);
  } else {
    check(skill.instructions.localPath === null && skill.instructions.contentHash === null, `${label}: source-only entry bundles content`);
  }
  for (const notice of skill.license.noticePaths) {
    const file = localFile(notice);
    check(file && readFileSync(file, 'utf8').trim().length > 50, `${label}: missing or empty notice`);
  }
  if (skill.package.kind === 'unknown') check(skill.package.files === null, `${label}: uninspected package must have null files`);
  else {
    check(Array.isArray(skill.package.files) && skill.package.files.length > 0, `${label}: missing inspected package inventory`);
    check(skill.package.kind !== 'single-file' || skill.package.files?.length === 1, `${label}: false single-file claim`);
    for (const file of skill.package.files ?? []) check(!file.startsWith('/') && !file.split('/').includes('..') && !file.includes('\\'), `${label}: unsafe supporting path`);
  }
  for (const method of skill.installMethods) {
    check(method.command.trim() && method.documentationUrl.startsWith('https://github.com/') && method.verifiedAt, `${label}: install command lacks original documentation`);
  }
  for (const relationship of skill.relationships) check(ids.has(relationship.targetId), `${label}: broken relationship`);
  if (skill.repository) check(skill.repository.stars === null || (Number.isFinite(skill.repository.stars) && skill.repository.stars >= 0 && skill.repository.starsCheckedAt), `${label}: invalid repository metric`);
}
const statuses = ['included-content', 'included-source-only', 'alias', 'excluded', 'unresolved'];
const accounts = manifest.listings ?? [];
check(accounts.length === manifest.discoveredCount, 'Every discovered listing must have a terminal accounting record');
check(new Set(accounts.map((a: any) => a.url)).size === manifest.discoveredCount, 'Accounting URLs must be unique');
for (const account of accounts) {
  check(statuses.includes(account.status), `Invalid status for ${account.url}`);
  check(account.reason, `Missing accounting reason for ${account.url}`);
  if (['included-content', 'included-source-only', 'alias'].includes(account.status)) check(ids.has(account.entryId), `Missing canonical target for ${account.url}`);
}
for (const status of statuses) check(accounts.filter((a: any) => a.status === status).length === manifest.counts[status], `Wrong ${status} count`);
check(Object.values(manifest.counts).reduce((total: number, n: unknown) => total + Number(n), 0) === manifest.discoveredCount, 'Accounting sum must equal discovery');
const search = read('data/search-index.json');
check(search.length === catalog.length && search.every((s: any) => ids.has(s.id) && !('instructions' in s)), 'Search index must cover canonical metadata without full content');
for (const category of categories) check(catalog.some(s => s.categories.includes(category.id)), `No actual records for ${category.label}`);
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
assert(catalog.length > 0);
console.log(`Catalog valid: ${catalog.length} canonical entries; ${accounts.length} listings accounted for; ${catalog.filter(s => s.instructions.availability === 'included').length} licensed instruction files.`);
