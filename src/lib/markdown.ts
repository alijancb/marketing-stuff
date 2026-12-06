import { Marked } from 'marked';
import sanitizeHtml from 'sanitize-html';

/** Source files are content, never executable HTML. No remote images or embeds. */
export function renderMarkdown(markdown: string, sourceUrl: string): string {
  const parser = new Marked({ gfm: true, breaks: false });
  const raw = parser.parse(markdown.replace(/^---\r?\n[\s\S]*?\r?\n---(?:\r?\n|$)/, ''), { async: false });
  return sanitizeHtml(raw, {
    allowedTags: ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'strong', 'em', 'del', 'blockquote', 'pre', 'code', 'a', 'hr', 'br', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
    allowedAttributes: { a: ['href', 'rel'], ol: ['start'], th: ['align'], td: ['align'] },
    allowedSchemes: ['https', 'http', 'mailto'],
    allowProtocolRelative: false,
    transformTags: {
      a: (_tag, attrs) => {
        const href = resolveSourceLink(attrs.href ?? '', sourceUrl);
        const attribs: Record<string, string> = href ? { href, rel: 'noopener noreferrer' } : {};
        return { tagName: 'a', attribs };
      },
      h1: 'h3', h2: 'h3', h3: 'h4', h4: 'h5',
    },
  });
}

export function resolveSourceLink(href: string, sourceUrl: string): string | null {
  if (!href || /[\u0000-\u001f\u007f]/.test(href) || href.startsWith('//')) return null;
  try {
    const result = new URL(href, sourceUrl);
    return ['https:', 'http:', 'mailto:'].includes(result.protocol) ? result.href : null;
  } catch { return null; }
}
