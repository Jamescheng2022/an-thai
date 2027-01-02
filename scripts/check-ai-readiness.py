"""Verify generated public discovery metadata against the built site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
BASE = 'https://an-thai.com/'
SERVICES = ('testing.html', 'steel-procurement.html', 'cement-mining-equipment.html', 'testing-instruments.html')


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside_heading = False
        self.heading = ''
        self.inside_schema = False
        self.buffer = ''
        self.schemas = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'h1' and not self.heading:
            self.inside_heading = True
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.inside_schema = True
            self.buffer = ''

    def handle_endtag(self, tag):
        if tag == 'h1':
            self.inside_heading = False
        if tag == 'script' and self.inside_schema:
            self.schemas.append(json.loads(self.buffer))
            self.inside_schema = False

    def handle_data(self, data):
        if self.inside_heading:
            self.heading += data
        if self.inside_schema:
            self.buffer += data


for prefix, language in (('', 'en'), ('zh/', 'zh-CN'), ('th/', 'th')):
    for page in SERVICES:
        metadata = Metadata()
        metadata.feed((DIST / prefix / page).read_text(encoding='utf-8'))
        schemas = [s for s in metadata.schemas if isinstance(s, dict) and s.get('@type') == 'Service']
        assert len(schemas) == 1, prefix + page
        service = schemas[0]
        assert service['name'] == ' '.join(metadata.heading.split()), prefix + page
        assert service['url'] == BASE + prefix + page and service['inLanguage'] == language, prefix + page
        assert service['provider']['url'] == BASE, prefix + page

llms = (DIST / 'llms.txt').read_text(encoding='utf-8')
updates = json.loads((ROOT / 'content/updates.json').read_text(encoding='utf-8'))['items']
for item in updates:
    if not item.get('slug'):
        assert item.get('status') != 'published' or item.get('verified') is not True
        continue
    url = BASE + 'updates/' + item['slug'] + '.html'
    assert (url in llms) == (item.get('status') == 'published' and item.get('verified') is True), url

urls = [element.text for element in ET.parse(DIST / 'sitemap.xml').iter() if element.tag.endswith('}loc')]
assert len(urls) == len(set(urls))
for url in urls:
    assert url.startswith(BASE), url
    path = urlsplit(url).path
    assert not path.startswith(('/api/', '/admin/', '/content/', '/studio/')), url

assert not (DIST / 'content').exists()
print(f'PASS: 12 localized service schemas, published updates, and {len(urls)} public sitemap URLs')
