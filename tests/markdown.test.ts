import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderMarkdown, resolveSourceLink } from '../src/lib/markdown';
const source = 'https://github.com/a/repo/blob/abc123/skills/copy/SKILL.md';

test('untrusted HTML, handlers, remote images and unsafe URLs cannot execute', () => {
  const html = renderMarkdown('<script>alert(1)</script>\n<iframe src="https://tracker.test"></iframe>\n<img src="https://tracker.test/a" onerror="alert(2)">\n\n[bad](javascript:alert%281%29)\n\n[safe](https://example.com)', source);
  assert.doesNotMatch(html, /<script|<iframe|<img|onerror|href="javascript:/);
  assert.match(html, /href="https:\/\/example.com\/?"/);
});
test('relative source links preserve revision and directory', () => {
  assert.equal(resolveSourceLink('references/guide.md', source), 'https://github.com/a/repo/blob/abc123/skills/copy/references/guide.md');
  assert.equal(resolveSourceLink('../shared.md', source), 'https://github.com/a/repo/blob/abc123/skills/shared.md');
  assert.equal(resolveSourceLink('//tracker.test', source), null);
  assert.equal(resolveSourceLink('data:text/html,bad', source), null);
  assert.equal(resolveSourceLink('java\nscript:alert(1)', source), null);
});
test('Markdown retains tables, lists and code; frontmatter is not rendered', () => {
  const html = renderMarkdown('---\nname: private-frontmatter\n---\n# Instructions\n\n- A step\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n```sh\necho "hello"\n```', source);
  assert.match(html, /<table>/); assert.match(html, /<ul>/); assert.match(html, /<pre><code>/);
  assert.doesNotMatch(html, /private-frontmatter/);
});
