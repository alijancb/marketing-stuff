import type { CatalogState } from './url-state';

/** Contains searchable metadata only. Full instructions never enter the search island. */
export type SearchRecord = {
  id: string;
  slug: string;
  title: string;
  summary: string;
  author: { name: string; role?: string };
  categories: string[];
  aliases: string[];
  tags: string[];
  originalCategories: string[];
  sourceOnly: boolean;
};
export type CategoryOption = { id: string; label: string };
export const PAGE_SIZE = 36;

export function normalizeSearch(value: string): string {
  return value.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('en').replace(/[-_]/g, ' ').replace(/\s+/g, ' ').trim();
}

export type IndexedSkill = {
  skill: SearchRecord;
  title: string;
  aliases: string[];
  summary: string;
  author: string;
  topics: string;
  haystack: string;
};

export function buildSearchIndex(skills: readonly SearchRecord[], categories: readonly CategoryOption[]): IndexedSkill[] {
  const categoryNames = new Map(categories.map(category => [category.id, category.label]));
  return skills.map(skill => {
    const title = normalizeSearch(skill.title);
    const aliases = skill.aliases.map(normalizeSearch);
    const summary = normalizeSearch(skill.summary);
    const author = normalizeSearch(skill.author.name);
    const topics = normalizeSearch([...skill.categories.flatMap(id => [id, categoryNames.get(id) ?? '']), ...skill.originalCategories, ...skill.tags].join(' '));
    return { skill, title, aliases, summary, author, topics, haystack: [title, ...aliases, summary, author, topics].join(' ') };
  });
}

export function filterSkills(index: readonly IndexedSkill[], state: CatalogState): SearchRecord[] {
  const query = normalizeSearch(state.q);
  const terms = query.split(' ').filter(Boolean);
  const ranked = index.flatMap(row => {
    if (state.category !== 'all' && !row.skill.categories.includes(state.category)) return [];
    if (!terms.every(term => row.haystack.includes(term))) return [];
    let score = 0;
    if (query) {
      if (row.title === query) score += 1000;
      else if (row.title.startsWith(query)) score += 400;
      else if (row.title.includes(query)) score += 250;
      if (row.aliases.includes(query)) score += 500;
      else if (row.aliases.some(alias => alias.includes(query))) score += 150;
      for (const term of terms) {
        if (row.title.includes(term)) score += 35;
        if (row.aliases.some(alias => alias.includes(term))) score += 25;
        if (row.topics.includes(term)) score += 12;
        if (row.author.includes(term)) score += 10;
        if (row.summary.includes(term)) score += 2;
      }
    }
    return [{ skill: row.skill, score }];
  });
  const byRelevance = Boolean(query) && state.sort !== 'az';
  return ranked.sort((a, b) => (byRelevance ? b.score - a.score : 0)
    || a.skill.title.localeCompare(b.skill.title, 'en', { sensitivity: 'base', numeric: true })
    || a.skill.author.name.localeCompare(b.skill.author.name, 'en')
    || a.skill.id.localeCompare(b.skill.id, 'en')).map(row => row.skill);
}

export function paginateSkills<T>(skills: readonly T[], requestedPage: number, pageSize = PAGE_SIZE) {
  const totalPages = Math.max(1, Math.ceil(skills.length / pageSize));
  const page = Math.min(totalPages, Math.max(1, Number.isSafeInteger(requestedPage) ? requestedPage : 1));
  return { page, totalPages, items: skills.slice((page - 1) * pageSize, page * pageSize), start: skills.length ? (page - 1) * pageSize + 1 : 0, end: Math.min(page * pageSize, skills.length) };
}

export function categoryCounts(skills: readonly SearchRecord[]): Map<string, number> {
  const counts = new Map<string, number>();
  const seen = new Set<string>();
  for (const skill of skills) {
    if (seen.has(skill.id)) continue;
    seen.add(skill.id);
    for (const id of new Set(skill.categories)) counts.set(id, (counts.get(id) ?? 0) + 1);
  }
  counts.set('all', seen.size);
  return counts;
}
