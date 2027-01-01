"""Write dist/.well-known/sr-connect.json: what the website's AI reception may answer from, and whether it is on.

The file holds only text that is already public: the pages listed in dist/sitemap.xml, cut into passages by their own
headings, plus content/assistant-core.json (the verified company facts from llms.txt). SR Chat reads it from this website,
so a page change is known to the assistant a few minutes after the site is published, and nothing has to be kept twice.
Off: aiReception.enabled = false in config/features.json. The fixed "we got your message" reply is then used again.
"""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
SITE = 'https://an-thai.com'
MAX_FILE, MAX_PASSAGES = 790_000, 1000
SKIP = {'script', 'style', 'nav', 'form', 'svg', 'template', 'noscript', 'button', 'select', 'dialog', 'video', 'iframe'}
BLOCK = {'p', 'li', 'div', 'section', 'article', 'td', 'th', 'tr', 'dt', 'dd', 'summary', 'figcaption', 'header', 'aside', 'table', 'ul', 'ol', 'details', 'blockquote', 'span', 'a', 'strong'}
VOID = {'br', 'img', 'input', 'hr', 'meta', 'link', 'source', 'wbr', 'col'}
SKIP_CLASS = re.compile(r'\b(insight-related|insight-cta|insight-breadcrumb|sr-only|qr-|direct-link|insight-direct-actions|m-fab|filter|home-cta-section|insight-toc|toc)\b')
LIST_PAGES = re.compile(r'^/(?:(?:zh|th)/)?(?:insights/|updates/|brochures\.html)$')
SIZE = {'en': 900, 'zh': 420, 'th': 800}


class Main(HTMLParser):
    """Headings and the text under them, from <main> only."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.inside, self.skip = [], 0, 0
        self.sections, self.head, self.buf, self.in_head = [], [], [], False

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            if tag == 'br':
                self.buf.append(' ')
            return
        a = dict(attrs)
        if tag == 'main':
            self.inside += 1
        hidden = 'hidden' in a or a.get('aria-hidden') == 'true' or tag in SKIP or SKIP_CLASS.search(a.get('class') or '') is not None or 'data-company-posts' in a
        self.stack.append((tag, hidden))
        if hidden:
            self.skip += 1
        if not self.inside or self.skip:
            return
        if tag in ('h1', 'h2', 'h3'):
            self.flush()
            self.in_head = True
        elif tag in BLOCK:
            self.buf.append('\n' if tag not in ('span', 'a', 'strong') else ' ')

    def handle_endtag(self, tag):
        if tag in VOID or not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, hidden = self.stack.pop()
            if hidden:
                self.skip -= 1
            if t == tag:
                break
        if tag == 'main':
            self.flush()
            self.inside -= 1
        if tag in ('h1', 'h2', 'h3'):
            self.in_head = False
        elif tag in BLOCK:
            self.buf.append('\n' if tag not in ('span', 'a', 'strong') else ' ')

    def handle_data(self, data):
        if self.inside and not self.skip:
            (self.head if self.in_head else self.buf).append(data)

    def flush(self):
        lines = [re.sub(r'\s+', ' ', x).strip() for x in ''.join(self.buf).split('\n')]
        body = [x for x in lines if len(x) > 1 and not re.fullmatch(r'[\W_]+|.*[→↗]', x)]
        if body:
            self.sections.append((re.sub(r'\s+', ' ', ''.join(self.head)).strip(), body))
        self.head, self.buf = [], []


def pieces(body, size):
    out, cur = [], ''
    for line in body:
        parts = [line] if len(line) <= size else re.findall(r'.{1,%d}(?:[.。;；!?！？\s]|$)' % size, line) or [line[:size]]
        for part in parts:
            if cur and len(cur) + len(part) + 2 > size:
                out.append(cur)
                cur = ''
            joiner = '' if not cur else (' ' if cur[-1] in '.。:：;；!?！？' else '; ')
            cur += joiner + part.strip()
    if cur:
        out.append(cur)
    return out


def main():
    features = json.loads((ROOT / 'config/features.json').read_text(encoding='utf-8'))
    ai, posts = features.get('aiReception') or {}, features.get('srChatInquiry') or {}
    out = DIST / '.well-known' / 'sr-connect.json'
    out.parent.mkdir(exist_ok=True)
    base = {'version': 1, 'company': {'name': 'AN-THAI Engineering', 'workspace': posts.get('workspace')}, 'assistant': {'enabled': ai.get('enabled') is True and posts.get('enabled') is True, 'staffLanguage': ai.get('staffLanguage', 'zh')}}
    if not base['assistant']['enabled']:
        out.write_text(json.dumps({**base, 'passages': []}) + '\n', encoding='utf-8')
        print('AI reception is off')
        return
    passages, seen = [], set()

    def add(lang, url, title, text, core=False):
        key = (lang, re.sub(r'\W+', '', text)[:160])
        if len(text) < 25 or key in seen:
            return
        seen.add(key)
        passages.append({'lang': lang, 'url': url, 'title': title[:110], 'text': text, **({'core': True} if core else {})})

    for p in json.loads((ROOT / 'content/assistant-core.json').read_text(encoding='utf-8'))['passages']:
        add(p['lang'], p['url'], p['title'], p['text'], True)
    urls = [x.text for x in ET.parse(DIST / 'sitemap.xml').iter() if x.tag.endswith('}loc')]
    # Main pages in every language before the long articles, so a size limit would cut the articles first.
    paths = sorted((u.replace(SITE, '') for u in urls), key=lambda u: ('/insights/' in u or '/updates/' in u, u))
    for path in paths:
        if LIST_PAGES.match(path):
            continue
        file = DIST / (path.lstrip('/') + ('index.html' if path.endswith('/') else ''))
        html = file.read_text(encoding='utf-8')
        page_lang = {'zh-CN': 'zh', 'th': 'th'}.get(re.search(r'<html[^>]*lang="([^"]+)"', html).group(1), 'en')
        page = re.sub(r'\s*[|｜].*$', '', re.search(r'<title>(.*?)</title>', html, re.S).group(1)).strip().replace('&amp;', '&')
        parser = Main()
        parser.feed(html)
        for head, body in parser.sections:
            title = page if not head or head in page else f'{page} · {head}'
            for text in pieces(body, SIZE[page_lang]):
                # Pages keep a few English lines on purpose: a passage is filed under the language it is written in.
                thai, han = len(re.findall(r'[\u0e00-\u0e7f]', text)), len(re.findall(r'[\u3400-\u9fff]', text))
                lang = 'th' if thai > 15 else 'zh' if han > 8 else 'en'
                if lang == page_lang:
                    add(lang, path, title, text)
    passages = passages[:MAX_PASSAGES]
    while len(json.dumps({**base, 'passages': passages}, ensure_ascii=False, separators=(',', ':')).encode()) > MAX_FILE:
        passages.pop()
    for lang in ('en', 'zh', 'th'):
        assert sum(p['lang'] == lang for p in passages) >= 20, f'Too few passages in {lang}'
    blob = json.dumps(passages, ensure_ascii=False)
    for word in ('audit_note', 'pending source', 'localhost', 'TODO'):
        assert word not in blob, f'{word!r} must not reach the assistant file'
    assert not re.search(r'\b(?:sk|re|key|pk)[-_][A-Za-z0-9_-]{16,}', blob), 'Something that looks like a key must not reach the assistant file'
    out.write_text(json.dumps({**base, 'passages': passages}, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    counts = {lang: sum(p['lang'] == lang for p in passages) for lang in ('en', 'zh', 'th')}
    print(f'PASS: assistant knowledge {len(passages)} passages {counts}, {out.stat().st_size // 1024} KB')


if __name__ == '__main__':
    sys.exit(main())
