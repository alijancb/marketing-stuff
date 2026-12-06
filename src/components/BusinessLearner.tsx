import { useEffect, useRef, useState, type SubmitEvent } from 'react';
import type { BusinessContext } from '../lib/business/types';
import CopyButton from './CopyButton';

function contextText(business: BusinessContext): string {
  return [`Business context: ${business.name}`, `Website: ${business.website}`, `Read: ${business.sources.map(source => source.retrievedAt).sort().at(-1) ?? business.createdAt}`,
    ...business.facts.map(fact => `${fact.label} (${fact.kind}): ${fact.value}\n${fact.evidence.map(e => `Source: ${business.sources.find(s => s.id === e.sourceId)?.url ?? ''}\nEvidence: ${e.quote}`).join('\n')}`),
    business.notes ? `User corrections (use these over conflicting website copy):\n${business.notes}` : '',
    'Website statements describe what the business claims. Inferred audiences and offers still need validation.',
    'Sources:', ...business.sources.map(s => `${s.title}: ${s.url}`)].filter(Boolean).join('\n\n');
}
async function api<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, { credentials: 'same-origin', ...init, headers: { 'Content-Type': 'application/json', ...init?.headers } });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(data?.error || 'Something went wrong. Please try again.');
  if (!data) throw new Error('The server did not return a business brief. Please try again.');
  return data;
}
export default function BusinessLearner() {
  const [url, setUrl] = useState('');
  const [businesses, setBusinesses] = useState<BusinessContext[]>([]);
  const [selected, setSelected] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notes, setNotes] = useState('');
  const [saving, setSaving] = useState(false);
  const [noteError, setNoteError] = useState('');
  const [savedMessage, setSavedMessage] = useState('');
  const pending = useRef(false);
  const notesPending = useRef(false);
  const resultHeading = useRef<HTMLHeadingElement>(null);
  const focusResult = useRef(false);
  const business = businesses.find(item => item.id === selected);

  useEffect(() => {
    if (focusResult.current && business && !busy) {
      focusResult.current = false;
      resultHeading.current?.focus({ preventScroll: true });
    }
  }, [business, busy]);

  useEffect(() => {
    let active = true;
    api<{ businesses: BusinessContext[] }>('/api/businesses/').then(data => {
      if (!active) return;
      setBusinesses(data.businesses); setSelected(data.businesses[0]?.id ?? '');
      setNotes(data.businesses[0]?.notes ?? '');
      setUrl(data.businesses[0]?.website ?? '');
    }).catch(e => { if (active) setError(e.message); }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  function remember(value: BusinessContext) {
    setBusinesses(previous => [value, ...previous.filter(item => item.id !== value.id)]);
    setSelected(value.id); setNotes(value.notes); setNoteError('');
  }
  async function learn(website: string) {
    if (pending.current || notesPending.current || loading) return;
    if (business && notes !== business.notes) { setNoteError('Save your correction before reading another website.'); return; }
    if (!website.trim()) { setError('Add your website to get started.'); return; }
    pending.current = true; setBusy(true); setError(''); setSavedMessage('');
    try {
      const host = (value: string) => { try { return new URL(/^https?:\/\//i.test(value) ? value : `https://${value}`).hostname.replace(/^www\./, ''); } catch { return ''; } };
      const businessId = businesses.find(item => host(item.website) === host(website.trim()))?.id;
      const { business: result } = await api<{ business: BusinessContext }>('/api/businesses/', { method: 'POST', body: JSON.stringify({ url: website.trim(), businessId }) });
      focusResult.current = true;
      remember(result); setUrl(result.website);
      setSavedMessage('Business context saved. You can come back to it in this browser.');
    } catch (e) { setError(e instanceof Error ? e.message : 'Couldn’t read this website. Try again.'); }
    finally { pending.current = false; setBusy(false); }
  }
  function submit(event: SubmitEvent<HTMLFormElement>) { event.preventDefault(); void learn(url); }
  async function saveNotes() {
    if (!business || notesPending.current || pending.current) return;
    notesPending.current = true; setSaving(true); setNoteError(''); setSavedMessage('');
    try {
      const data = await api<{ business: BusinessContext }>(`/api/businesses/${business.id}/`, { method: 'PATCH', body: JSON.stringify({ notes, revision: business.revision }) });
      remember(data.business); setSavedMessage('Correction saved. It stays with this business when you refresh the website.');
    } catch (e) { setNoteError(e instanceof Error ? e.message : 'Couldn’t save your correction. Try again.'); }
    finally { notesPending.current = false; setSaving(false); }
  }
  async function forget() {
    if (!business || busy || saving || !window.confirm(`Forget the saved context for ${business.name}?`)) return;
    notesPending.current = true; setSaving(true); setNoteError('');
    try {
      await api(`/api/businesses/${business.id}/`, { method: 'DELETE', body: '{}' });
      const remaining = businesses.filter(item => item.id !== business.id);
      setBusinesses(remaining); setSelected(remaining[0]?.id ?? ''); setNotes(remaining[0]?.notes ?? '');
      setUrl(remaining[0]?.website ?? '');
      setSavedMessage('Business context removed.');
    } catch (e) { setNoteError(e instanceof Error ? e.message : 'Couldn’t remove this business. Try again.'); }
    finally { notesPending.current = false; setSaving(false); }
  }
  const hasDraft = Boolean(business && notes !== business.notes);
  return <section className="business-learner" aria-label="Learn your business">
    <form className="learn-form" onSubmit={submit}>
      <label htmlFor="business-url">Your website</label>
      <div className="website-input-row">
        <input id="business-url" name="website" type="text" inputMode="url" autoComplete="url" autoCapitalize="none" spellCheck={false} placeholder="yourwebsite.com" maxLength={2048} value={url} readOnly={busy} onChange={event => { setUrl(event.target.value); setError(''); }} aria-describedby={error ? 'learn-error' : 'learn-hint'} aria-invalid={Boolean(error) || undefined} />
        <button className="button primary" type="submit" aria-disabled={busy || loading || saving || hasDraft || undefined} aria-busy={busy || undefined} onClick={event => { if (hasDraft) { event.preventDefault(); setNoteError('Save your correction before reading another website.'); } }}>Learn my business</button>
      </div>
      <p id="learn-hint" className="learn-hint">Reads public pages. Saves your context for next time.</p>
      <p className="learn-status" role="status">{busy ? 'Reading your website and building your brief…' : loading ? 'Loading your saved businesses…' : savedMessage}</p>
      {error && <p id="learn-error" className="form-error" role="alert">{error}</p>}
    </form>
    {businesses.length > 1 && <div className="business-switcher"><label htmlFor="saved-business">Your businesses</label><select id="saved-business" value={selected} disabled={busy || saving || hasDraft} onChange={event => {
      const next = businesses.find(item => item.id === event.target.value); setSelected(event.target.value); setNotes(next?.notes ?? ''); setUrl(next?.website ?? ''); setNoteError(''); setSavedMessage('');
    }}>{businesses.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></div>}
    {business && <article className="business-brief" aria-labelledby="business-name">
      <header className="brief-heading"><div><p className="brief-label">Your business context</p><h2 id="business-name" ref={resultHeading} tabIndex={-1}>{business.name}</h2><a className="business-domain" href={business.website} rel="noreferrer" target="_blank">{new URL(business.website).hostname}</a></div><span className="saved-badge">Saved</span></header>
      <dl className="business-facts">{business.facts.map(fact => <div key={fact.key}><dt>{fact.label}</dt><dd>{fact.value}{fact.kind === 'inferred' && fact.key === 'audience' && <span className="fact-caveat">Working assumption · confirm with customers</span>}{fact.evidence.length > 0 && <span className="fact-evidence">{fact.kind === 'inferred' ? 'Source-based summary' : 'Sources'} {Array.from(new Set(fact.evidence.map(e => e.sourceId))).map(id => {
        const source = business.sources.find(s => s.id === id);
        const number = business.sources.findIndex(s => s.id === id) + 1;
        return source && <a key={id} href={source.url} target="_blank" rel="noreferrer" aria-label={`Source ${number}: ${source.title}`} title={source.title}>[{number}]</a>;
      })}</span>}</dd></div>)}</dl>
      {business.warnings.length > 0 && <p className="brief-note">{business.warnings.join(' ')}</p>}
      <details className="business-corrections" open={hasDraft || undefined}><summary>{business.notes ? 'Your corrections' : 'Add a correction'}</summary>
        <label htmlFor="business-notes">What should Stuff know or correct?</label>
        <textarea id="business-notes" value={notes} maxLength={4000} rows={3} readOnly={saving || busy} onChange={e => { setNotes(e.target.value); setSavedMessage(''); }} placeholder="For example: our main customers are small agencies, not enterprise teams." />
        <div className="correction-actions"><button className="button" type="button" aria-disabled={!hasDraft || saving || busy || undefined} onClick={() => { if (hasDraft && !saving && !busy) void saveNotes(); }}>Save correction</button>{hasDraft && <span>Not saved yet</span>}</div>
        {noteError && <p className="form-error" role="alert">{noteError}</p>}
      </details>
      <details className="business-sources"><summary>{business.sources.length} pages read · sources</summary><ol>{business.sources.map(source => <li key={source.id}><a href={source.url} target="_blank" rel="noreferrer">{source.title}</a><p>{source.description || source.text.slice(0,200)}</p></li>)}</ol>{business.socialLinks.length > 0 && <p className="brief-note">Profiles linked by the site (not yet researched): {business.socialLinks.map((link, i) => <a key={link} href={link} target="_blank" rel="noreferrer">{i ? ' · ' : ''}{new URL(link).hostname}</a>)}</p>}</details>
      <div className="brief-actions"><CopyButton text={contextText(business)} label="Copy context" success="Context copied. Paste it into your next AI conversation." /><button className="text-button" type="button" aria-disabled={busy || saving || hasDraft || undefined} onClick={() => { if (!busy && !saving && !hasDraft) void learn(business.website); }}>Refresh website</button></div>
      <div className="brief-meta"><span>Saved for this browser · {new Date(business.updatedAt).toLocaleDateString('en', { month: 'short', day: 'numeric' })}</span><button className="text-button" type="button" onClick={() => void forget()} disabled={busy || saving}>Forget business</button></div>
    </article>}
  </section>;
}
