/** The directory's entire interactive view can be reconstructed from a URL. */
export type SortOrder = 'auto' | 'az' | 'relevance';
export type CatalogState = { q: string; category: string; sort: SortOrder; page: number };
export const DEFAULT_STATE: CatalogState = { q: '', category: 'all', sort: 'auto', page: 1 };

export function readUrlState(search: string, categoryIds: readonly string[]): CatalogState {
  const params = new URLSearchParams(search);
  const category = params.get('category') ?? 'all';
  const sort = params.get('sort');
  const rawPage = params.get('page') ?? '1';
  const parsedPage = /^\d+$/.test(rawPage) ? Number(rawPage) : 1;
  return {
    q: (params.get('q') ?? '').slice(0, 500),
    category: categoryIds.includes(category) ? category : 'all',
    sort: sort === 'az' || sort === 'relevance' ? sort : 'auto',
    page: Number.isSafeInteger(parsedPage) && parsedPage > 0 ? parsedPage : 1,
  };
}

export function directoryUrl(state: CatalogState): string {
  const params = new URLSearchParams();
  const query = state.q.trim().replace(/\s+/g, ' ');
  if (query) params.set('q', query);
  if (state.category !== 'all') params.set('category', state.category);
  if (state.sort !== 'auto') params.set('sort', state.sort);
  if (state.page > 1) params.set('page', String(state.page));
  const search = params.toString();
  return search ? `/skills/?${search}` : '/skills/';
}

/** Only a validated directory query may be used as a detail page's return link. */
export function safeReturnToDirectory(value: string | null, categoryIds: readonly string[]): string {
  if (!value || !value.startsWith('/') || value.startsWith('//') || value.includes('\\')) return '/skills/';
  try {
    const url = new URL(value, 'https://directory.invalid');
    // Older shared detail links used the homepage as their directory return path.
    if (url.origin !== 'https://directory.invalid' || !['/', '/skills/'].includes(url.pathname)) return '/skills/';
    return directoryUrl(readUrlState(url.search, categoryIds));
  } catch {
    return '/skills/';
  }
}
