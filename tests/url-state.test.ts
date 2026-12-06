import test from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULT_STATE, directoryUrl, readUrlState, safeReturnToDirectory } from '../src/lib/url-state';
const ids = ['paid-ads', 'seo-ai-search'];

test('URL state round trips query, category, explicit sorting, and page', () => {
  const state = { q: 'ad copy', category: 'paid-ads', sort: 'az' as const, page: 2 };
  assert.equal(directoryUrl(state), '/skills/?q=ad+copy&category=paid-ads&sort=az&page=2');
  assert.deepEqual(readUrlState(new URL(directoryUrl(state), 'https://stuff.marketing').search, ids), state);
  assert.equal(directoryUrl(DEFAULT_STATE), '/skills/');
});

test('unknown filters and malformed pages fall back safely', () => {
  for (const page of ['-1', '0', 'abc', '1.5', '1e3', 'Infinity', '99999999999999999999']) {
    assert.equal(readUrlState(`?page=${page}`, ids).page, 1, page);
  }
  assert.deepEqual(readUrlState('?category=unknown&sort=stars', ids), DEFAULT_STATE);
  assert.equal(readUrlState('?q=' + 'x'.repeat(600), ids).q.length, 500);
});

test('return paths only accept the local directory and retain validated filters', () => {
  const allowed = '/skills/?q=ad+copy&category=paid-ads&page=2';
  assert.equal(safeReturnToDirectory(allowed, ids), allowed);
  for (const input of [null, '', 'https://evil.test/', '//evil.test/', '/\\evil.test/', '/about/', '/skills/example/', '/%2f%2fevil.test', 'javascript:alert(1)', '/\n/evil.test/']) {
    assert.equal(safeReturnToDirectory(input, ids), '/skills/', String(input));
  }
  assert.equal(safeReturnToDirectory('/?q=seo&category=unknown&sort=madeup&untrusted=foo#other', ids), '/skills/?q=seo');
});

test('legacy directory return URLs migrate without losing the selected result set', () => {
  assert.equal(safeReturnToDirectory('/?q=email&category=paid-ads&sort=az&page=2', ids), '/skills/?q=email&category=paid-ads&sort=az&page=2');
  assert.equal(safeReturnToDirectory('/', ids), '/skills/');
  assert.equal(safeReturnToDirectory('/skills/', ids), '/skills/');
});
