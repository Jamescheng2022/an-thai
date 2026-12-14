"""Read-only public SEO and crawler audit for the published site or a preview."""
import argparse
import concurrent.futures
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser

PRODUCTION = 'https://an-thai.com'
PRIVATE_PREFIXES = ('/api/', '/studio/', '/content/', '/admin/')


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonical = []
        self.alternates = {}
        self.schemas = []
        self.links = []
        self.in_json = False
        self.buffer = ''

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical.append(attrs.get('href'))
        if tag == 'link' and attrs.get('rel') == 'alternate' and attrs.get('hreflang'):
            self.alternates[attrs['hreflang']] = attrs.get('href')
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_json = True
            self.buffer = ''

    def handle_data(self, data):
        if self.in_json:
            self.buffer += data

    def handle_endtag(self, tag):
        if tag == 'script' and self.in_json:
            try:
                self.schemas.append(json.loads(self.buffer))
            except ValueError:
                self.schemas.append({'parse_error': True})
            self.in_json = False


def get(base, path, headers=None):
    request = urllib.request.Request(base + path, headers=headers or {'User-Agent': 'Mozilla/5.0 AI-readiness-audit'})
    try:
        response = urllib.request.urlopen(request, timeout=20)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return {
            'status': response.status,
            'url': response.geturl(),
            'headers': {k.lower(): v for k, v in response.headers.items()},
            'body': response.read().decode('utf-8', errors='replace'),
        }


def schema_types(obj):
    if isinstance(obj, list):
        return sorted({t for value in obj for t in schema_types(value)})
    if isinstance(obj, dict):
        found = obj.get('@type', [])
        found = [found] if isinstance(found, str) else found
        return sorted(set(found + [t for value in obj.values() for t in schema_types(value)]))
    return []


def audit_page(base, path):
    try:
        response = get(base, path)
        page = Page()
        page.feed(response['body'])
        expected = PRODUCTION + ('/' if path == '/' else path)
        return {
            'path': path, 'status': response['status'],
            'final_url': response['url'], 'canonical': page.canonical,
            'canonical_matches': page.canonical == [expected],
            'alternates': page.alternates, 'schema_types': schema_types(page.schemas),
            'schema_parse_error': any('parse_error' in s for s in page.schemas if isinstance(s, dict)),
            'headers': {k: response['headers'].get(k) for k in ('content-type', 'x-robots-tag', 'server', 'cf-ray')},
        }
    except Exception as error:
        return {'path': path, 'error': str(error)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default=PRODUCTION)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    base = args.base.rstrip('/')
    sitemap = get(base, '/sitemap.xml')
    root = ET.fromstring(sitemap['body'])
    locs = [el.text for el in root.iter() if el.tag.endswith('}loc') and el.text]
    paths = sorted({urllib.parse.urlsplit(url).path or '/' for url in locs})
    paths += ['/cases/', '/zh/cases/', '/th/cases/']
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        pages = list(executor.map(lambda path: audit_page(base, path), sorted(set(paths))))
    bots = {}
    for bot in ('Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ClaudeBot'):
        try:
            response = get(base, '/', {'User-Agent': bot})
            bots[bot] = {'status': response['status'], 'content_type': response['headers'].get('content-type')}
        except Exception as error:
            bots[bot] = {'error': str(error)}
    variants = []
    for accept in ('text/html', 'text/markdown', 'text/html'):
        response = get(base, '/', {'User-Agent': 'Mozilla/5.0 AI-readiness-audit', 'Accept': accept})
        variants.append({'accept': accept, 'status': response['status'], 'content_type': response['headers'].get('content-type'), 'vary': response['headers'].get('vary'), 'cache': response['headers'].get('cache-control'), 'body_sample': response['body'][:80]})
    robots = get(base, '/robots.txt')
    llms = get(base, '/llms.txt')
    report = {
        'observed_at': datetime.now(timezone.utc).isoformat(), 'base': base,
        'sitemap_status': sitemap['status'], 'sitemap_count': len(locs),
        'sitemap_private_paths': [url for url in locs if urllib.parse.urlsplit(url).path.startswith(PRIVATE_PREFIXES)],
        'robots_status': robots['status'], 'robots': robots['body'],
        'llms_status': llms['status'], 'llms_urls': re.findall(r'https://an-thai\.com/[^\s)]+', llms['body']),
        'bots': bots, 'content_negotiation': variants, 'pages': pages,
    }
    with open(args.output, 'w', encoding='utf-8') as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
    issues = [p for p in pages if p.get('status') != 200 or not p.get('canonical_matches') or p.get('schema_parse_error')]
    print(f"Audited {len(pages)} public pages; {len(issues)} status/canonical/schema issues; evidence {args.output}")
    for issue in issues:
        print(json.dumps(issue, ensure_ascii=False))


if __name__ == '__main__':
    main()
