"""Check every generated page, locale target, asset, anchor, metadata and schema."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re

root=Path(__file__).resolve().parent.parent/'dist'
class Doc(HTMLParser):
    def __init__(self, html):
        super().__init__();self.tags=[];self.ids=set();self.script=False;self.text=[];self.schemas=[];self.feed(html)
    def handle_starttag(self,t,a):
        a=dict(a);self.tags.append((t,a))
        if 'id' in a:self.ids.add(a['id'])
        if t=='script':self.script=a.get('type')=='application/ld+json'
    def handle_endtag(self,t):
        if t=='script':self.script=False
    def handle_data(self,d):
        if self.script:self.schemas.append(json.loads(d))
        else:self.text.append(d)
for preview in (root/'_qa').glob('*.html'):
    assert 'noindex,nofollow' in preview.read_text(encoding='utf-8'), preview
docs={p.relative_to(root).as_posix():Doc(p.read_text(encoding='utf-8')) for p in root.rglob('*.html') if '_qa' not in p.relative_to(root).parts and not p.relative_to(root).as_posix().startswith('studio/')}
repo_root = Path(__file__).resolve().parent.parent
insight_count = len(list((repo_root/'content/insights').glob('*.json')))
updates_data = json.loads((repo_root/'content/updates.json').read_text(encoding='utf-8'))
pub_update_count = sum(1 for u in updates_data.get('items', []) if u.get('status') == 'published' and u.get('verified') is True)
expanded_services = json.loads((repo_root/'content/expanded-services.json').read_text(encoding='utf-8'))
expected_docs = (15 * 3) + 3 + 3 + 3 + insight_count + 3 + pub_update_count + 3 * len(expanded_services)
assert len(docs) == expected_docs, f"Expected {expected_docs} docs, got {len(docs)}"
for loc_prefix in ('', 'zh/', 'th/'):
    for service in expanded_services:
        assert f'{loc_prefix}services/{service["slug"]}/index.html' in docs
    assert f'{loc_prefix}services/index.html' in docs, f'Missing {loc_prefix}services/index.html'
    assert f'{loc_prefix}cement-mining-equipment.html' in docs, f'Missing {loc_prefix}cement-mining-equipment.html'
    assert f'{loc_prefix}data-centers.html' in docs, f'Missing {loc_prefix}data-centers.html'
    assert f'{loc_prefix}updates/index.html' in docs, f'Missing {loc_prefix}updates/index.html'
assert not (root/'content').exists(), 'Authoring content/ directory must not be packaged in dist'
assert not (root/'content/project-references-review.json').exists(), 'Internal review-only leads must not be packaged in dist'
assert not (root/'content/image_evidence.json').exists(), 'Internal image evidence ledger with unapproved URLs must not be packaged in dist'
assert not (root/'content/cases.json').exists(), 'Undisclosed cases registry must not be packaged in dist'
assert not (root/'content/cases-ai-index.json').exists(), 'Undisclosed cases AI index must not be packaged in dist'
assert not (root/'cases/case-template.html').exists(), 'Case template must not be packaged in dist/cases'
assert not (root/'assets/images/cases').exists(), 'Rights-held assets/images/cases must not be packaged in dist'
links=0
for name,d in docs.items():
    language='zh-CN' if name.startswith('zh/') else 'th' if name.startswith('th/') else 'en'
    assert ('html',{'lang':language}) in d.tags, name
    alternatives=[a for t,a in d.tags if t=='link' and a.get('rel')=='alternate']
    standalone = (name.startswith('insights/') and name != 'insights/index.html') or (name.startswith('updates/') and name != 'updates/index.html')
    assert {a['hreflang'] for a in alternatives}==(set() if standalone else {'en','zh-CN','th','x-default'}),name
    assert len([a for t,a in d.tags if t=='link' and a.get('rel')=='canonical'])==1,name
    assert len([a for t,a in d.tags if t=='h1'])==1,name
    lang_switches = [a for t,a in d.tags if (t=='a' and 'data-language' in a) or (t=='button' and 'data-lang' in a)]
    assert len(lang_switches) in (0, 3), name
    for t,a in d.tags:
        if t=='img':assert a.get('alt','').strip(),name
        urls = []
        if 'href' in a: urls.append(a['href'])
        if 'src' in a: urls.append(a['src'])
        if 'srcset' in a:
            for item in a['srcset'].split(','):
                item = item.strip()
                if item: urls.append(item.split()[0])
        for target_url in urls:
            u=urlsplit(target_url)
            if u.netloc and u.netloc!='an-thai.com':continue
            if u.scheme and u.scheme not in ['http','https']:continue
            target=u.path.lstrip('/') if u.path.startswith('/') else str(Path(name).parent/u.path)
            if not u.path:target=name
            if target.endswith('/') or target in ['', '.']:target=target.rstrip('/')+'/index.html' if target not in ['', '.'] else 'index.html'
            assert (root/target).exists(),(name,target_url,target)
            if u.fragment and target in docs:assert unquote(u.fragment) in docs[target].ids,(name,target_url)
            links+=1
    if language in ['en','th'] and not name.endswith(('insights.html', 'insights/index.html', 'updates/index.html')):assert not re.search('[\u3400-\u9fff]', ''.join(d.text).replace('中文','')),name
    print('PASS',name,language,'navigation, alternate languages, links, images, metadata, JSON-LD')
if (root/'steel-procurement.html').exists():
    sitemap_text = (root/'sitemap.xml').read_text(encoding='utf-8')
    assert 'https://an-thai.com/steel-procurement.html' in sitemap_text, 'Missing steel-procurement in dist/sitemap.xml'
print('PASS:',len(docs),'pages;',links,'local links and assets checked')
