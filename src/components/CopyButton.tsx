import { useEffect, useId, useRef, useState } from 'react';

interface Props {
  text?: string;
  targetId?: string;
  url?: string;
  label: string;
  success: string;
  className?: string;
}

export default function CopyButton({ text, targetId, url, label, success, className = '' }: Props) {
  const [feedback, setFeedback] = useState('');
  const [busy, setBusy] = useState(false);
  const [fallback, setFallback] = useState<string | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);
  const inFlight = useRef(false);
  const fallbackRef = useRef<HTMLTextAreaElement>(null);
  const fallbackId = useId();

  useEffect(() => {
    if (fallback !== null) {
      fallbackRef.current?.focus();
      fallbackRef.current?.select();
    }
  }, [fallback]);

  async function readPayload(): Promise<string> {
    if (url) {
      const controller = new AbortController();
      const timeout = window.setTimeout(() => controller.abort(), 15000);
      try {
        const response = await fetch(url, { signal: controller.signal, cache: 'no-cache' });
        if (!response.ok || response.headers.get('content-type')?.includes('text/html')) throw new Error('Text unavailable');
        const value = await response.text();
        if (!value.trim()) throw new Error('Text unavailable');
        return value;
      } finally {
        window.clearTimeout(timeout);
      }
    }
    const value = text ?? (targetId ? document.getElementById(targetId)?.textContent : null);
    if (!value) throw new Error('Text unavailable');
    return value;
  }

  async function copy() {
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    setFeedback('Copying…');
    setFallback(null);
    setLoadFailed(false);
    const payload = readPayload();
    // A clipboard permission error can arrive before the network response.
    // Keep the response handled, then use it for exact manual copying below.
    void payload.catch(() => {});
    try {
      if (!navigator.clipboard) throw new Error('Clipboard unavailable');
      if (url && navigator.clipboard.write && typeof ClipboardItem !== 'undefined') {
        // Start the clipboard request inside the click gesture. The content
        // promise lets browsers with strict activation rules wait for fetch.
        const content = payload.then(value => new Blob([value], { type: 'text/plain' }));
        void content.catch(() => {});
        await navigator.clipboard.write([new ClipboardItem({ 'text/plain': content })]);
      } else {
        await navigator.clipboard.writeText(await payload);
      }
      setFeedback(success);
    } catch {
      try {
        setFallback(await payload);
        setFeedback('Couldn’t copy. Select the text below and copy it manually.');
      } catch {
        setLoadFailed(true);
        setFeedback('Couldn’t load the text. Try again or open the text directly.');
      }
    } finally {
      inFlight.current = false;
      setBusy(false);
    }
  }

  return <div className="copy-action">
    <button type="button" className={`button ${className}`.trim()} aria-disabled={busy || undefined} aria-busy={busy || undefined} onClick={copy}>{label}</button>
    <span className="copy-feedback" role="status">{feedback}</span>
    {fallback !== null && <div className="copy-fallback">
      <label htmlFor={fallbackId}>Copy manually</label>
      <textarea id={fallbackId} ref={fallbackRef} className="copy-fallback-text" value={fallback} readOnly rows={5} spellCheck={false} onFocus={event => event.currentTarget.select()} />
      <p>Press ⌘C on Mac or Ctrl+C on Windows to copy the selected text.</p>
    </div>}
    {loadFailed && url && <a className="copy-direct-link" href={url}>Open plain text</a>}
  </div>;
}
