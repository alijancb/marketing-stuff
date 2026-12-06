import { useEffect, useMemo, useRef, useState } from 'react';
import { buildSearchIndex, categoryCounts, filterSkills, paginateSkills, type CategoryOption, type SearchRecord } from '../lib/search';
import { DEFAULT_STATE, directoryUrl, readUrlState, type CatalogState } from '../lib/url-state';
import SkillCard from './SkillCard';

type Props = { skills: SearchRecord[]; categories: CategoryOption[] };

export default function CatalogExplorer({ skills, categories }: Props) {
  const [state, setState] = useState<CatalogState>({ ...DEFAULT_STATE });
  const [ready, setReady] = useState(false);
  const [announcement, setAnnouncement] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const resultHeading = useRef<HTMLParagraphElement>(null);
  const categoryIds = useMemo(() => categories.map(category => category.id), [categories]);
  const index = useMemo(() => buildSearchIndex(skills, categories), [skills, categories]);
  const counts = useMemo(() => categoryCounts(skills), [skills]);
  const matches = useMemo(() => filterSkills(index, state), [index, state.q, state.category, state.sort]);
  const page = paginateSkills(matches, state.page);
  const actualState = { ...state, page: page.page };
  const returnUrl = directoryUrl(actualState);
  const hasFilters = Boolean(state.q || state.category !== 'all');
  const sort = !state.q.trim() ? 'az' : state.sort === 'auto' ? 'relevance' : state.sort;

  useEffect(() => {
    const restore = () => setState(readUrlState(window.location.search, categoryIds));
    restore();
    setReady(true);
    window.addEventListener('popstate', restore);
    return () => window.removeEventListener('popstate', restore);
  }, [categoryIds]);

  useEffect(() => {
    if (!ready) return;
    // Clamp bad query parameters and page numbers without adding a history entry.
    if (`${window.location.pathname}${window.location.search}` !== returnUrl) window.history.replaceState(null, '', returnUrl);
  }, [ready, returnUrl]);

  useEffect(() => {
    if (!ready) return;
    const timer = window.setTimeout(() => setAnnouncement(`${matches.length} ${matches.length === 1 ? 'skill' : 'skills'} found. Page ${page.page} of ${page.totalPages}.`), 450);
    return () => window.clearTimeout(timer);
  }, [ready, matches.length, page.page, page.totalPages, state.q, state.category]);

  function update(next: CatalogState, history: 'push' | 'replace' = 'push') {
    const target = directoryUrl(next);
    if (target !== `${window.location.pathname}${window.location.search}`) window.history[history === 'push' ? 'pushState' : 'replaceState'](null, '', target);
    setState(next);
  }

  function goToPage(nextPage: number) {
    update({ ...state, page: nextPage });
    window.requestAnimationFrame(() => {
      resultHeading.current?.focus({ preventScroll: true });
      resultHeading.current?.scrollIntoView({ block: 'start' });
    });
  }

  function clearFilters() {
    update({ ...DEFAULT_STATE });
    input.current?.focus();
  }

  return (
    <section className="catalog-explorer" aria-label="Skill directory">
      <div className="search-controls">
        <div className="search-field">
          <label htmlFor="skill-search">Search skills</label>
          <div className="search-input-wrap">
            <input ref={input} className="search-input" id="skill-search" name="q" type="search" placeholder="Search by task, skill, or author" value={state.q} maxLength={500} onChange={event => update({ ...state, q: event.target.value, page: 1 }, 'replace')} autoComplete="off" />
            {state.q && <button className="clear-search" type="button" onClick={() => { update({ ...state, q: '', page: 1 }, 'replace'); input.current?.focus(); }}>Clear<span className="sr-only"> search</span></button>}
          </div>
        </div>
      </div>

      <details className="catalog-filters">
        <summary>Filter by category{state.category !== 'all' && <span className="selected-category"> · {categories.find(category => category.id === state.category)?.label}</span>}</summary>
        <div className="category-filters" role="group" aria-label="Filter by category">
          <button type="button" className={`category-filter${state.category === 'all' ? ' is-active' : ''}`} aria-pressed={state.category === 'all'} onClick={() => update({ ...state, category: 'all', page: 1 })}>All skills <span className="category-count">{counts.get('all') ?? 0}</span></button>
          {categories.map(category => <button type="button" className={`category-filter${state.category === category.id ? ' is-active' : ''}`} key={category.id} aria-pressed={state.category === category.id} onClick={() => update({ ...state, category: category.id, page: 1 })}>{category.label} <span className="category-count">{counts.get(category.id) ?? 0}</span></button>)}
        </div>
      </details>

      <div className="results-toolbar">
        <p className="result-count" ref={resultHeading} tabIndex={-1}>{matches.length.toLocaleString('en')} {matches.length === 1 ? 'skill' : 'skills'}{hasFilters ? ' found' : ''}</p>
        <div className="sort-control">
          <label htmlFor="skill-sort">Sort by</label>
          <select id="skill-sort" value={sort} onChange={event => update({ ...state, sort: event.target.value === 'az' ? 'az' : 'relevance', page: 1 })}>
            {state.q.trim() && <option value="relevance">Relevance</option>}
            <option value="az">A–Z</option>
          </select>
        </div>
      </div>
      <p className="sr-only" role="status" aria-live="polite" aria-atomic="true">{announcement}</p>

      {skills.length === 0 ? <div className="empty-state"><h2>The catalog is being updated</h2><p>Skill listings are temporarily unavailable. Please check back soon.</p></div>
        : matches.length === 0 ? <div className="empty-state"><h2>No skills found</h2><p>Try another search or clear the filters.</p><button type="button" className="button" onClick={clearFilters}>Clear filters</button></div>
          : <ul className="skills-grid">{page.items.map(skill => <SkillCard key={skill.id} skill={skill} categories={categories} returnUrl={returnUrl} />)}</ul>}

      {matches.length > 0 && <nav className="pagination" aria-label="Result pages">
        <button type="button" className="button" disabled={page.page <= 1} onClick={() => goToPage(page.page - 1)}>Previous</button>
        <span>Page {page.page} of {page.totalPages}</span>
        <button type="button" className="button" disabled={page.page >= page.totalPages} onClick={() => goToPage(page.page + 1)}>Next</button>
      </nav>}
    </section>
  );
}
