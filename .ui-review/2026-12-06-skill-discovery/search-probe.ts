import { writeFileSync } from 'node:fs';
import { catalog, categories, searchRecords } from '../../src/lib/catalog';
import { buildSearchIndex, filterSkills } from '../../src/lib/search';

const index = buildSearchIndex(searchRecords, categories);
const queries = ['copywriting', 'copywritting', 'increase conversions', 'CRO', 'write ad copy', 'ad copy'];
const results = queries.map(q => {
  const matches = filterSkills(index, { q, category: 'all', sort: 'relevance', page: 1 });
  return { query: q, total: matches.length, firstSix: matches.slice(0, 6).map(s => ({ title: s.title, author: s.author.name, sourceOnly: s.sourceOnly })) };
});
const repeatedTitles = new Map<string, number>();
for (const skill of catalog) repeatedTitles.set(skill.title.toLowerCase(), (repeatedTitles.get(skill.title.toLowerCase()) ?? 0) + 1);
const repeated = [...repeatedTitles.values()].filter(n => n > 1);
const report = {
  scope: 'Direct function probes of current local code; not browser interaction or user testing',
  catalogSize: catalog.length,
  instructionsIncluded: searchRecords.filter(s => !s.sourceOnly).length,
  sourceOnly: searchRecords.filter(s => s.sourceOnly).length,
  repeatedTitleGroups: repeated.length,
  skillsWithRepeatedTitle: repeated.reduce((a, b) => a + b, 0),
  results,
};
writeFileSync(new URL('./search-probe.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
