import { useState } from 'react';

interface Props { text?: string; targetId?: string; label: string; success: string }
export default function CopyButton({ text, targetId, label, success }: Props) {
  const [feedback, setFeedback] = useState('');
  const [busy, setBusy] = useState(false);
  async function copy() {
    setBusy(true);
    setFeedback('');
    try {
      const value = text ?? (targetId ? document.getElementById(targetId)?.textContent : null);
      if (!value || !navigator.clipboard) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(value);
      setFeedback(success);
    } catch { setFeedback('Couldn’t copy. Select the text below and copy it manually.'); }
    finally { setBusy(false); }
  }
  return <div className="copy-action">
    <button type="button" className="button" disabled={busy} onClick={copy}>{label}</button>
    <span className="copy-feedback" role="status">{feedback}</span>
  </div>;
}
