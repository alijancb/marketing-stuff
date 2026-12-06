import records from '../../data/catalog.json';
import categoryData from '../../data/categories.json';
import manifestData from '../../data/import-manifest.json';
import type { SkillRecord } from '../types/catalog';
import type { SearchRecord, CategoryOption } from './search';

export const catalog = records as SkillRecord[];
export const categories = categoryData as CategoryOption[];
export const manifest = manifestData;
export const searchRecords: SearchRecord[] = catalog.map(skill => ({
  id: skill.id, slug: skill.slug, title: skill.title, summary: skill.summary,
  author: { name: skill.author.name, role: skill.author.role },
  categories: skill.categories, aliases: skill.aliases, tags: skill.tags,
  originalCategories: skill.originalCategories,
  sourceOnly: skill.instructions.availability !== 'included',
}));
export function categoryLabel(id: string): string { return categories.find(category => category.id === id)?.label ?? id; }
export function displayDate(date: string | null): string {
  if (!date) return 'Not recorded';
  return new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Asia/Almaty' }).format(new Date(date));
}
