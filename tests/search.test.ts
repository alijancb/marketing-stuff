import test from 'node:test';
import assert from 'node:assert/strict';
import { buildSearchIndex, categoryCounts, filterSkills, normalizeSearch, paginateSkills, type SearchRecord } from '../src/lib/search';
import { DEFAULT_STATE } from '../src/lib/url-state';

const categories = [{ id: 'paid-ads', label: 'Paid Ads' }, { id: 'copywriting-content', label: 'Copywriting & Content' }];
function skill(id: string, values: Partial<SearchRecord> = {}): SearchRecord {
  return { id, slug: id, title: id, summary: 'A marketing task.', author: { name: 'Publisher' }, categories: ['paid-ads'], aliases: [], tags: [], originalCategories: [], sourceOnly: true, ...values };
}

test('searches every record before pagination, including records after the first page', () => {
  const skills = Array.from({ length: 100 }, (_, i) => skill(`Skill ${String(i).padStart(3, '0')}`));
  skills.push(skill('Unique audience analysis', { summary: 'Find the target audience.' }));
  const matches = filterSkills(buildSearchIndex(skills, categories), { ...DEFAULT_STATE, q: 'audience analysis' });
  assert.equal(matches.length, 1);
  assert.equal(paginateSkills(matches, 1).items[0].id, 'Unique audience analysis');
});

test('ranks exact and close titles above incidental descriptions with stable alphabetic ties', () => {
  const records = [skill('a', { title: 'A campaign planner', summary: 'Includes ad copy advice.' }), skill('b', { title: 'Ad copy review' }), skill('c', { title: 'Ad copy' })];
  const result = filterSkills(buildSearchIndex(records, categories), { ...DEFAULT_STATE, q: ' AD   COPY ' });
  assert.deepEqual(result.map(row => row.id), ['c', 'b', 'a']);
  const alphabetical = filterSkills(buildSearchIndex(records, categories), { ...DEFAULT_STATE, q: 'ad copy', sort: 'az' });
  assert.deepEqual(alphabetical.map(row => row.id), ['a', 'c', 'b']);
});

test('matches aliases, author, category labels, tags, and summary across fields', () => {
  const record = skill('audience', { title: 'Audience', author: { name: 'Éloïse' }, aliases: ['old audience research'], tags: ['B2B'], summary: 'Segmentation for teams.' });
  const index = buildSearchIndex([record], categories);
  for (const q of ['old audience', 'eloise', 'paid ads', 'B2B segmentation', 'eloise B2B']) {
    assert.equal(filterSkills(index, { ...DEFAULT_STATE, q }).length, 1, q);
  }
  assert.equal(filterSkills(index, { ...DEFAULT_STATE, q: 'B2B nonexistent' }).length, 0);
});

test('combines category filtering and search; counts each canonical skill once', () => {
  const shared = skill('shared', { categories: ['paid-ads', 'paid-ads', 'copywriting-content'], summary: 'Improve creative.' });
  const records = [shared, skill('other', { categories: ['copywriting-content'], summary: 'Improve creative.' })];
  const matches = filterSkills(buildSearchIndex(records, categories), { ...DEFAULT_STATE, category: 'paid-ads', q: 'creative' });
  assert.deepEqual(matches.map(row => row.id), ['shared']);
  const counts = categoryCounts([...records, shared]);
  assert.equal(counts.get('all'), 2);
  assert.equal(counts.get('paid-ads'), 1);
  assert.equal(counts.get('copywriting-content'), 2);
});

test('pagination clamps invalid and excessive values and handles zero results', () => {
  const records = Array.from({ length: 75 }, (_, i) => i);
  assert.deepEqual(paginateSkills(records, 999).items, [72, 73, 74]);
  assert.equal(paginateSkills(records, -1).page, 1);
  assert.equal(paginateSkills(records, Number.NaN).page, 1);
  assert.equal(paginateSkills(records, 2).items.length, 36);
  assert.deepEqual(paginateSkills([], 999), { page: 1, totalPages: 1, items: [], start: 0, end: 0 });
});

test('search normalization tolerates accents, case, hyphens, and repeated whitespace', () => {
  assert.equal(normalizeSearch('  ÉMAIL_lifecycle   Launch  '), 'email lifecycle launch');
});
