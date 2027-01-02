"""Focused regression for translated articles on the existing static builder."""
from pathlib import Path
import copy
import importlib.util
import json
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('insights_locale_check', ROOT/'scripts/build-insights.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

title = 'A genuine English sample'
zh = '工业厂房屋面检查'
th = 'การตรวจหลังคาโรงงาน'
url = 'https://example.org/published-engineering-reference'
figs = [dict(image=f'assets/images/detail{i}.webp',image_alt=f'Figure {i}',caption=f'Caption {i}',declaration='Synthetic test fixture',width=300,height=180) for i in (1,2)]
base = dict(slug='roof-test',title=title,description='Engineering QA example for manufacturers.',author='AN-THAI Engineering',date='2026-12-21',image='assets/images/roof.webp',image_alt='Roof fixture',image_caption='Roof',image_width=300,image_height=180,cta_route='engineering',cta_label='Send Roof Scope',cta_note='Share your plans.',sections=[dict(heading='Review',paragraphs=['Review the approved roof assembly.'], figures=figs,links=[dict(label='Reference',url=url)])],faq=[])
translations = {}
for lang, label, para in [('zh',zh,'以批准的屋面系统为准。'),('th',th,'ตรวจตามแบบหลังคาที่อนุมัติ')]:
    translations[lang]=dict(title=label,description=para,image_alt=label,image_caption=para,cta_label=label,cta_note=para,sections=[dict(heading=label,paragraphs=[para],figures=[dict(image_alt=f'{label} {i}',caption=para,declaration=label) for i in (1,2)],links=[dict(label=label,url=url)])])
sample=copy.deepcopy(base)
sample['translations']=translations
legacy=copy.deepcopy(base)
legacy.update(slug='original-english',date='2026-12-20')
source_shell=(ROOT/'insights.html').read_text(encoding='utf-8')
with tempfile.TemporaryDirectory() as tmp:
    m.ROOT=Path(tmp)
    p=m.ROOT
    for path in ('templates','dist/th','dist/zh','assets/images','content/insights'):
        (p/path).mkdir(parents=True)
    for x in (p/'dist/insights.html', p/'dist/th/insights.html', p/'dist/zh/insights.html'):
        x.write_text(source_shell,encoding='utf-8')
    (p/'dist/sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>')
    (p/'dist/llms.txt').write_text('# Fixture')
    shutil.copyfile(ROOT/'templates/article.html',p/'templates/article.html')
    # Loader verifies paths and metadata only; real image decode is a separate publication check.
    for name in ('roof.webp','detail1.webp','detail2.webp'):
        (p/'assets/images'/name).touch()
    for a in (sample,legacy):
        (p/'content/insights'/f'{a["slug"]}.json').write_text(json.dumps(a,ensure_ascii=False),encoding='utf-8')
    m.generate()
    routes = {'en':'insights/roof-test.html','zh':'zh/insights/roof-test.html','th':'th/insights/roof-test.html'}
    for lang, route in routes.items():
        page=(p/'dist'/route).read_text(encoding='utf-8')
        assert f'<html lang="{m.ARTICLE_LOCALES[lang]}"' in page
        assert f'<link rel="canonical" href="{m.BASE}{route}">' in page
        assert f'"inLanguage": "{m.ARTICLE_LOCALES[lang]}"' in page
        for k,v in routes.items():
            assert f'hreflang="{m.ARTICLE_LOCALES[k]}" href="{m.BASE}{v}"' in page
        name = {'en':title,'zh':zh,'th':th}[lang]
        assert f'<h1 class="insight-title">{name}</h1>' in page
        if lang!='en':
            assert translations[lang]['sections'][0]['paragraphs'][0] in page
            assert 'Review the approved roof assembly.' not in page
            assert f'href="/{lang}/contact.html?type=engineering#enquiry-form"' in page
            index=(p/'dist'/lang/'insights/index.html').read_text(encoding='utf-8')
            assert f'href="/{route}">{name}</a>' in index
            assert 'href="/insights/original-english.html"' in index
            assert not (p/'dist'/lang/'insights/original-english.html').exists()
        assert page.count('insight-body-figure')==2
    locs={x.text for x in ET.parse(p/'dist/sitemap.xml').iter() if x.tag.endswith('}loc')}
    assert {m.BASE+x for x in routes.values()} <= locs
    legacy_page=(p/'dist/insights/original-english.html').read_text(encoding='utf-8')
    assert not re.search(r'<link rel="alternate".*hreflang',legacy_page)
    assert 'href="/zh/insights/index.html"' in legacy_page
    bad_sample=copy.deepcopy(sample)
    bad_sample['translations']['zh']['sections'][0]['links'][0]['url']='https://example.org/wrong'
    try:
        m.validate_translations(bad_sample,'fixture')
        raise RuntimeError('Changed source accepted')
    except AssertionError:
        pass
    bad_sample=copy.deepcopy(sample)
    bad_sample['translations']['th']['sections']=[]
    try:
        m.validate_translations(bad_sample,'fixture')
        raise RuntimeError('Empty translation accepted')
    except AssertionError:
        pass
print('PASS: complete translated bodies, reciprocal hreflang, canonical, localized index and CTA, shared validated figures, English-only backwards compatibility, sitemap, fail-closed data.')
