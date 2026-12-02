import DOMPurify from 'dompurify';
import { marked } from 'marked';

export function renderMarkdown(text: string, options: {tables?: boolean} = {}): string {
  if (typeof window === 'undefined') return text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
  return DOMPurify.sanitize(marked.parse(text, { async: false }), {
    ALLOWED_TAGS: ['p', 'strong', 'em', 'ul', 'ol', 'li', 'code', 'pre', 'blockquote', 'a', 'br', 'h3', 'h4',
      ...(options.tables ? ['table', 'thead', 'tbody', 'tr', 'th', 'td'] : [])],
    ALLOWED_ATTR: ['href', 'title']
  });
}
