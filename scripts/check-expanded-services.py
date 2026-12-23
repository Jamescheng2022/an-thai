"""Validate compiled service routes, content, translations, links and public data."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
DIST=ROOT/'dist'
BASE='https://an-thai.com'
DATA=json.loads((ROOT/'content/expanded-services.json').read_text())
LANGS={'':'en','zh/':'zh-CN','th/':'th'}
class Doc(HTMLParser):
    def __init__(self,path):
        super().__init__(convert_charrefs=True);self.tags=[];self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
def doc(url):
    p=DIST/urlsplit(url).path.strip('/')
    return Doc(p/'index.html' if p.is_dir() else p)
def exists(url):
    p=DIST/unquote(urlsplit(url).path).lstrip('/')
    return (p/'index.html' if p.is_dir() else p).is_file()
expected={f'{BASE}/{prefix}services/{s["slug"]}/' for s in DATA for prefix in LANGS}
sitemap={x.text for x in ET.parse(DIST/'sitemap.xml').iter() if x.tag.endswith('}loc')}
assert expected<=sitemap
for prefix,lang in LANGS.items():
    hub=doc(f'/{prefix}services/')
    hub_hrefs={a.get('href') for t,a in hub.tags if t=='a'}
    for s in DATA:
        path=f'/{prefix}services/{s["slug"]}/';d=doc(path)
        assert path in hub_hrefs
        assert [a.get('lang') for t,a in d.tags if t=='html']==[lang]
        assert sum(t=='h1' for t,a in d.tags)==1
        assert [a['href'] for t,a in d.tags if t=='link' and a.get('rel')=='canonical']==[BASE+path]
        alts={a['hreflang']:a['href'] for t,a in d.tags if t=='link' and a.get('rel')=='alternate'}
        assert alts=={**{code:f'{BASE}/{p}services/{s["slug"]}/' for p,code in LANGS.items()},'x-default':f'{BASE}/services/{s["slug"]}/'}
        ids=[a['id'] for t,a in d.tags if 'id' in a]; assert len(ids)==len(set(ids)),path
        assert sum(t=='details' for t,a in d.tags)>=4
        raw=(DIST/path.strip('/')/'index.html').read_text(encoding='utf-8')
        assert all(x not in raw for x in ['Historical field reference', 'not an AN-THAI project', '非安泰承建项目', '历史现场参考', 'ไม่ใช่โครงการของ AN-THAI', 'ภาพอ้างอิงในอดีต'])
        anchors=[a for t,a in d.tags if t=='a']
        for a in anchors:
            link=a.get('href','')
            if link.startswith(('#','mailto:','tel:','https:','http:')) or not link:continue
            assert exists(urljoin(path,link)),(path,link)
        for t,a in d.tags:
            if t in ['img','script'] and a.get('src','').startswith('/'):
                assert exists(a['src']),(path,a['src'])
        assert any(a.get('href','').startswith('/'+prefix+'contact.html?route=testing&category=') for a in anchors)
        assert all(x not in (DIST/path.strip('/')/'index.html').read_text() for x in ['866,050','707 焊口','QO-P12','drive.google.com/file/d/11QOm','Jianhua PV brochure'])
    for f in ('index.html','testing.html','data-centers.html','steel-procurement.html'):
        d=doc('/'+prefix+f); assert any(a.get('id')=='specialized-services-entry' for t,a in d.tags),(prefix,f)
print('PASS: 12 route, title, language, reciprocal hreflang, canonical, images, links, FAQ, inquiry, privacy and sitemap checks')
