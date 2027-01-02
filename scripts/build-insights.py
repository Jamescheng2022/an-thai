"""Render trusted editorial JSON with escaped text; no runtime dependencies."""
from pathlib import Path
from html import escape
from datetime import date
from urllib.parse import unquote, urlsplit
import json
import posixpath
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'
e = escape

CTA_LABELS = {
    'en': 'Read article',
    'zh': '阅读文章',
    'th': 'อ่านบทความ'
}

CTA_ROUTES = {'engineering', 'steel', 'powder', 'instruments', 'data-center'}

def valid_https_reference(raw):
    if not isinstance(raw, str) or not raw.startswith('https://'):
        return False
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in raw):
        return False
    try:
        part = urlsplit(raw)
        return part.scheme == 'https' and bool(part.hostname) and not part.username and not part.password
    except ValueError:
        return False

def normalize_image_path(raw_path):
    if not isinstance(raw_path, str):
        return ''
    s = unquote(raw_path.strip())
    s = s.replace('\\', '/')
    s = posixpath.normpath(s)
    s = s.lstrip('/')
    while s.startswith('./'):
        s = s[2:].lstrip('/')
    return s.lower()

def parse_svg_dimensions(svg_path):
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
        if not root.tag.endswith('svg'):
            return None
        w_attr = root.attrib.get('width')
        h_attr = root.attrib.get('height')
        if w_attr and h_attr:
            w_str = w_attr.strip()
            h_str = h_attr.strip()
            if w_str.lower().endswith('px'):
                w_str = w_str[:-2].strip()
            if h_str.lower().endswith('px'):
                h_str = h_str[:-2].strip()
            if not w_str.endswith('%') and not h_str.endswith('%'):
                return int(float(w_str)), int(float(h_str))
        viewbox = root.attrib.get('viewBox')
        if viewbox:
            parts = [float(val) for val in viewbox.replace(',', ' ').split()]
            if len(parts) == 4:
                return int(parts[2]), int(parts[3])
    except (ET.ParseError, ValueError):
        return None
    return None


def count_words(a):
    text_chunks = [a['title'], a['description']]
    for s in a.get('sections', []):
        text_chunks.append(s.get('heading', ''))
        text_chunks.extend(s.get('paragraphs', []))
        figures = s.get('figures', [])
        if 'figure' in s and isinstance(s['figure'], dict):
            figures = [s['figure']] + list(figures)
        for fig in figures:
            text_chunks.extend([fig.get('caption', ''), fig.get('declaration', '')])
    for faq in a.get('faq', []):
        text_chunks.extend([faq.get('question', ''), faq.get('answer', '')])
    full_text = ' '.join(str(chunk) for chunk in text_chunks)
    return len(re.findall(r"\b[A-Za-z0-9'-]+\b", full_text))

# Adding a slug here needs an independent review of that article.
PHOTO_FIRST_SLUGS = {'geotechnical-investigation-data-handover', 'instrumented-spun-piles-load-transfer'}

ARTICLE_LOCALES = {'en': 'en', 'zh': 'zh-CN', 'th': 'th'}
ARTICLE_LABELS = {
    'en': ('Home', 'Feed', 'By', 'Related articles', 'Browse all Insights', 'Engineering Discussion', 'Discuss your project', 'Frequently asked questions'),
    'zh': ('首页', '资讯', '作者：', '相关文章', '浏览全部资讯', '工程咨询', '讨论您的项目', '常见问题'),
    'th': ('หน้าแรก', 'บทความ', 'โดย', 'บทความที่เกี่ยวข้อง', 'ดูบทความทั้งหมด', 'ปรึกษาด้านวิศวกรรม', 'ปรึกษาโครงการของคุณ', 'คำถามที่พบบ่อย'),
}

def article_path(a, lang='en'):
    prefix = f'/{lang}' if lang != 'en' and lang in a.get('translations', {}) else ''
    return f'{prefix}/insights/{a["slug"]}.html'

def localized_article(a, lang):
    if lang == 'en':
        return a
    data = a['translations'][lang]
    result = {**a, **{k:v for k,v in data.items() if k != 'sections'}}
    result['sections'] = []
    for base, translated in zip(a['sections'], data['sections']):
        figures = ([base['figure']] if isinstance(base.get('figure'), dict) else []) + base.get('figures', [])
        shared = {k:v for k,v in base.items() if k not in ('figure', 'figures', 'links')}
        result['sections'].append({**shared, **{k:v for k,v in translated.items() if k != 'figures'},
            'figures': [{**f, **caption} for f, caption in zip(figures, translated.get('figures', []))]})
    return result

def validate_translations(a, source):
    translations = a.get('translations', {})
    assert isinstance(translations, dict) and set(translations) <= {'zh', 'th'}, (source, 'unsupported translation locale')
    def required(item, fields):
        assert isinstance(item, dict), (source, 'invalid translation mapping')
        for field in fields:
            assert isinstance(item.get(field), str) and item[field].strip(), (source, 'missing translated text', field)
    for lang, item in translations.items():
        fields = ('title','description','image_alt','image_caption','cta_label','cta_note')
        required(item, fields)
        assert set(item) <= set(fields) | {'sections','faq'}, (source, 'translation overrides a shared field', lang)
        assert len(item['description']) <= 160, (source, 'localized description too long', lang)
        assert isinstance(item.get('sections'), list) and len(item['sections']) == len(a['sections']), (source, 'incomplete translated sections', lang)
        for base, sect in zip(a['sections'], item['sections']):
            required(sect, ('heading',))
            assert set(sect) <= {'heading','paragraphs','figures','links'}, (source, 'invalid localized section field')
            assert isinstance(sect.get('paragraphs'), list) and sect['paragraphs'] and all(isinstance(x, str) and x.strip() for x in sect['paragraphs']), (source, 'missing translated body', lang)
            base_figures = ([base['figure']] if isinstance(base.get('figure'), dict) else []) + base.get('figures', [])
            figures = sect.get('figures', [])
            assert isinstance(figures, list) and len(figures) == len(base_figures), (source, 'missing translated figure text', lang)
            for figure in figures:
                required(figure, ('image_alt','caption','declaration'))
                assert set(figure) == {'image_alt','caption','declaration'}, (source, 'localized figure cannot replace assets')
            source_links = sect.get('links', [])
            assert isinstance(source_links, list) and [v.get('url') for v in source_links] == [v.get('url') for v in base.get('links', [])], (source, 'localized article changed or omitted sources')
            for link in source_links: required(link, ('label',))
        faqs = item.get('faq', [])
        assert isinstance(faqs, list) and len(faqs) == len(a.get('faq', [])), (source, 'incomplete localized FAQ')
        for faq in faqs: required(faq, ('question','answer'))

def load_articles(directory):
    articles = []
    for source in sorted(directory.glob('*.json')):
        a = json.loads(source.read_text(encoding='utf-8'))
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', a['slug']), source
        assert a['slug'] == source.stem, source
        for key in ['title', 'description', 'author', 'image_alt']:
            assert isinstance(a[key], str) and a[key].strip(), (source, key)
        assert len(a['description']) <= 160, (source, 'description exceeds 160 characters')
        date.fromisoformat(a['date'])
        assert isinstance(a.get('image'), str) and a['image'].strip(), (source, 'image')
        canonical_cover = normalize_image_path(a['image'])
        assert canonical_cover.startswith('assets/') and '..' not in Path(canonical_cover).parts, (source, 'invalid cover image')
        assert (ROOT/canonical_cover).is_file(), (source, 'missing cover image')
        a['image'] = canonical_cover
        assert all(type(a[k]) is int and a[k] > 0 for k in ['image_width', 'image_height']), source
        if canonical_cover.endswith('.svg'):
            assert parse_svg_dimensions(ROOT/canonical_cover) == (a['image_width'], a['image_height']), (source, 'cover SVG dimensions mismatch')
        assert a['sections'] and all(s['heading'] and s['paragraphs'] for s in a['sections']), source

        # Validate inline body visuals per visual contract
        body_figures = []
        body_image_canonicals = []
        for s in a['sections']:
            figs = s.get('figures', [])
            if 'figure' in s and isinstance(s['figure'], dict):
                figs = [s['figure']] + list(figs)
            for fig in figs:
                assert isinstance(fig, dict), (source, 'invalid figure format')
                for fkey in ['image', 'image_alt', 'caption', 'declaration']:
                    assert isinstance(fig.get(fkey), str) and fig[fkey].strip(), (source, fkey)
                canonical_fig = normalize_image_path(fig['image'])
                assert canonical_fig.startswith('assets/') and '..' not in Path(canonical_fig).parts, (source, f'invalid figure image: {fig["image"]}')
                assert (ROOT/canonical_fig).is_file(), (source, f'missing body figure image: {fig["image"]}')
                assert canonical_fig != canonical_cover, (source, 'body figure repeats cover image')
                assert all(type(fig.get(k)) is int and fig[k] > 0 for k in ['width', 'height']), (source, 'figure dimensions')
                if canonical_fig.endswith('.svg'):
                    assert parse_svg_dimensions(ROOT/canonical_fig) == (fig['width'], fig['height']), (source, 'figure SVG dimensions mismatch')
                fig['image'] = canonical_fig
                if any(key in fig for key in ('mobile_image', 'mobile_width', 'mobile_height')):
                    assert all(key in fig for key in ('mobile_image', 'mobile_width', 'mobile_height')), (source, 'incomplete mobile figure fields')
                    canonical_mobile = normalize_image_path(fig['mobile_image'])
                    assert canonical_mobile.startswith('assets/') and '..' not in Path(canonical_mobile).parts, (source, 'invalid mobile image path')
                    assert (ROOT/canonical_mobile).is_file(), (source, 'missing mobile image')
                    assert canonical_mobile not in (canonical_fig, canonical_cover), (source, 'mobile image repeats desktop or cover')
                    assert all(type(fig[key]) is int and fig[key] > 0 for key in ('mobile_width', 'mobile_height')), (source, 'mobile figure dimensions')
                    if canonical_mobile.endswith('.svg'):
                        assert parse_svg_dimensions(ROOT/canonical_mobile) == (fig['mobile_width'], fig['mobile_height']), (source, 'mobile SVG dimensions mismatch')
                    fig['mobile_image'] = canonical_mobile
                    body_image_canonicals.append(canonical_mobile)
                body_figures.append(fig)
                body_image_canonicals.append(canonical_fig)

        assert len(body_image_canonicals) == len(set(body_image_canonicals)), (source, 'duplicate body figure images')
        for s in a['sections']:
            if 'links' in s:
                assert isinstance(s['links'], list), (source, 'invalid source link list')
                for link in s['links']:
                    assert isinstance(link, dict), (source, 'invalid source link')
                    assert isinstance(link.get('label'), str) and link['label'].strip(), (source, 'missing source label')
                    assert valid_https_reference(link.get('url')), (source, 'invalid source URL')
        if 'cta_route' in a:
            assert a['cta_route'] in CTA_ROUTES, (source, 'unknown CTA route')
        for field in ('cta_label', 'cta_note'):
            if field in a:
                assert isinstance(a[field], str) and a[field].strip(), (source, field)
        word_count = count_words(a)
        min_figures = 2 if word_count <= 600 else 3 if word_count <= 1200 else 4
        # A documented photo-first exception prevents padding a long technical review with irrelevant imagery.
        # The exception is intentionally narrow: two distinct body photographs, a specific rationale,
        # and the normal asset/duplication checks above still apply.
        if 'photo_first_review_note' in a:
            assert a['slug'] in PHOTO_FIRST_SLUGS, (source, 'photo-first exception not approved for this article')
            note = a['photo_first_review_note']
            assert isinstance(note, str) and len(note.strip()) >= 60, (source, 'photo-first review rationale missing')
            assert len(body_figures) >= 2, (source, 'photo-first review requires two distinct body photographs')
            assert all(f['image'].lower().endswith(('.webp','.jpg','.jpeg','.png')) and f.get('declaration') == 'Industry photograph' for f in body_figures), (source, 'photo-first exception requires photographs')
        else:
            assert len(body_figures) >= min_figures, (
                source,
                f'Visual contract failed: word count {word_count} requires >= {min_figures} distinct body visuals, got {len(body_figures)}'
            )

        validate_translations(a, source)
        articles.append(a)
    return sorted(articles, key=lambda a: (a['date'], a['slug']), reverse=True)

CREDIT_FREE_STAND_IN = {}

def share_visual(a):
    return CREDIT_FREE_STAND_IN.get(a['image'], (a['image'], a['image_alt'], a.get('image_width'), a.get('image_height')))

def render(a, articles, shell, lang='en'):
    url = BASE.rstrip('/')+article_path(a, lang)
    prefix = '' if lang == 'en' else '/'+lang
    locale = ARTICLE_LOCALES[lang]
    ui = ARTICLE_LABELS[lang]
    a = localized_article(a, lang)
    share_src, share_alt = share_visual(a)[:2]
    image = BASE+share_src
    graph = [
        {'@type':'Article', 'headline':a['title'], 'description':a['description'],
         'image':image, 'datePublished':a['date'], 'author':{'@type':'Organization', 'name':a['author']},
         'publisher':{'@type':'Organization', 'name':'AN-THAI Engineering Company Limited'},
         'mainEntityOfPage':url, 'inLanguage':locale},
        {'@type':'BreadcrumbList', 'itemListElement':[
            {'@type':'ListItem', 'position':1, 'name':ui[0], 'item':BASE.rstrip('/')+prefix+'/'},
            {'@type':'ListItem', 'position':2, 'name':ui[1], 'item':BASE.rstrip('/')+prefix+'/insights/'},
            {'@type':'ListItem', 'position':3, 'name':a['title'], 'item':url}]}]
    faq = a.get('faq', [])
    if faq:
        graph.append({'@type':'FAQPage', 'mainEntity':[{'@type':'Question', 'name':f['question'],
            'acceptedAnswer':{'@type':'Answer', 'text':f['answer']}} for f in faq]})

    def render_section(s):
        h = '<h2>' + e(s['heading']) + '</h2>'
        p = ''.join('<p>' + e(para) + '</p>' for para in s['paragraphs'])
        figs = s.get('figures', [])
        if 'figure' in s and isinstance(s['figure'], dict):
            figs = [s['figure']] + list(figs)
        figures_html = ''
        for fig in figs:
            img = (
                f'<img src="/{e(fig["image"], quote=True)}" alt="{e(fig["image_alt"], quote=True)}" width="{fig["width"]}" height="{fig["height"]}" loading="lazy" decoding="async">'
            )
            if fig.get('mobile_image'):
                img = (
                    '<picture>'
                    f'<source media="(max-width: 600px)" srcset="/{e(fig["mobile_image"], quote=True)}" width="{fig["mobile_width"]}" height="{fig["mobile_height"]}">'
                    + img + '</picture>'
                )
            if '/editorial/' in fig['image'] and not any(x in fig['image'] for x in ('/pit-field-',)):
                img = '<a class="engineering-figure-link" href="/'+e(fig['image'], quote=True)+'" target="_blank" rel="noopener" aria-label="Open full-size engineering diagram">'+img+'</a>'
            figures_html += (
                '<figure class="insight-body-figure">' + img
                + '<figcaption>'
                f'<span class="figure-caption">{e(fig["caption"])}</span>'
                f'<span class="figure-declaration">{e(fig["declaration"])}</span>'
                + ('<a class="engineering-figure-expand" href="/'+e(fig['image'], quote=True)+'" target="_blank" rel="noopener">View full-size diagram</a>' if '/editorial/' in fig['image'] and not any(x in fig['image'] for x in ('/pit-field-',)) else '') +
                '</figcaption></figure>'
            )
        links_html = ''
        if s.get('links'):
            links_html = '<ul class="insight-source-links">' + ''.join(
                f'<li><a href="{e(link["url"], quote=True)}" rel="noopener noreferrer">{e(link["label"])}</a></li>'
                for link in s['links']
            ) + '</ul>'
        return f'<section class="insight-section">{h}{p}{figures_html}{links_html}</section>'

    sections = ''.join(render_section(s) for s in a['sections'])
    faqs = '<section class="insight-faq"><h2>'+e(ui[7])+'</h2><div class="faq-list">'+''.join('<details open><summary>'+e(f['question'])+'</summary><p>'+e(f['answer'])+'</p></details>' for f in faq)+'</div></section>' if faq else ''
    unit_set = set(derive_units(a).split())
    candidates = [x for x in articles if x['slug'] != a['slug']]
    related = sorted(candidates, key=lambda x: len(unit_set.intersection(derive_units(x).split())), reverse=True)[:3]
    related_html = ''.join('<li><a href="'+article_path(x,lang)+'"><span>'+e(x.get('translations',{}).get(lang,{}).get('title',x['title']))+'</span><span class="arrow" aria-hidden="true">→</span></a></li>' for x in related)
    related_html = '<ul class="insight-related-list">'+related_html+'</ul>' if related else '<p><a class="arrow-link" href="'+prefix+'/insights/">'+e(ui[4])+' <span>→</span></a></p>'
    caption = e(a.get('image_caption') or a['image_alt'])
    route = a.get('cta_route')
    if route == 'data-center':
        cta_href = '/contact.html?type=data-center&ref=data-center#enquiry-form'
    elif route in CTA_ROUTES:
        cta_href = '/contact.html?type=' + route + '#enquiry-form'
    else:
        cta_href = '/contact.html'
    cta_label = a.get('cta_label') or 'Contact AN-THAI'
    cta_note = a.get('cta_note') or 'Connect with AN-THAI to discuss the relevant project scope and requirements.'
    primary_unit = derive_units(a).split()[0] if derive_units(a) else 'testing'
    cta_target_key = 'data-centers' if route == 'data-center' else (route or 'contact')
    values = {'title':e(a['title']), 'author':e(a['author']), 'date':e(a['date']),
        'slug':e(a["slug"], quote=True), 'unit':e(primary_unit, quote=True), 'cta_target_key':e(cta_target_key, quote=True),
        'cta_href':e(prefix+cta_href, quote=True), 'cta_label':e(cta_label), 'cta_note':e(cta_note),
        'image':e('/'+a['image']), 'image_alt':e(a['image_alt']), 'image_caption':caption,
        'width':str(a['image_width']), 'height':str(a['image_height']),
        'sections':sections, 'faq':faqs, 'related':related_html}
    body = (ROOT/'templates/article.html').read_text(encoding='utf-8')
    if '/editorial/' in a['image'] and not any(x in a['image'] for x in ('/pit-field-',)):
        body = body.replace('<figcaption class="insight-lead-caption">{{image_caption}}</figcaption>', '<figcaption class="insight-lead-caption">{{image_caption}} <a class="engineering-figure-expand" href="{{image}}" target="_blank" rel="noopener">View full-size diagram</a></figcaption>')
    if lang != 'en':
        body = (body.replace('aria-label="Breadcrumb"', 'aria-label="'+e(ui[1], quote=True)+'"')
                    .replace('href="/index.html">Home', 'href="'+prefix+'/">'+e(ui[0]))
                    .replace('href="/insights/">Feed', 'href="'+prefix+'/insights/">'+e(ui[1]))
                    .replace('>By {{author}}', '>'+e(ui[2])+' {{author}}')
                    .replace('>Related articles<', '>'+e(ui[3])+'<')
                    .replace('>Engineering Discussion<', '>'+e(ui[5])+'<')
                    .replace('>Discuss your project<', '>'+e(ui[6])+'<')
                    .replace('href="/contact.html#direct-qr"', 'href="'+prefix+'/contact.html#direct-qr"'))
    for key, value in values.items(): body = body.replace('{{'+key+'}}', value)
    shell = re.sub(r'<main.*?</main>', lambda _:body, shell, flags=re.S)
    shell = re.sub(r'<title>.*?</title>', lambda _:'<title>'+e(a['title'])+' | AN-THAI Engineering</title>', shell)
    shell = re.sub(r'<link rel="alternate"[^>]*>', '', shell)
    shell = re.sub(r'<nav class="language-switch".*?</nav>', '', shell, flags=re.S)
    languages = {'en', *a.get('translations', {})}
    nav=[] 
    for key, label in (('en','EN'), ('zh','中文'), ('th','ไทย')):
        href = article_path(a, key) if key in languages else f'/{key}/insights/index.html'
        active = ' aria-current="true"' if key == lang else ''
        nav.append(f'<a href="{href}" class="lang-btn" data-language="{key}" data-lang="{key.upper()}" lang="{ARTICLE_LOCALES[key]}" hreflang="{ARTICLE_LOCALES[key]}"{active} aria-pressed="{str(key==lang).lower()}">{label}</a>')
    article_lang_nav = '<nav class="lang-switch" aria-label="Language">' + ''.join(nav) + '</nav>'
    shell = re.sub(r'<html\s+lang="[^"]+"', f'<html lang="{locale}"', shell, count=1)
    shell = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: article_lang_nav, shell, flags=re.S)
    shell = re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>', '', shell)
    shell = re.sub(r'<link rel="canonical"[^>]*>', '', shell)
    shell = re.sub(r'<script type="application/ld\+json">.*?</script>', '', shell, flags=re.S)
    head = '<link rel="canonical" href="'+url+'"><meta name="description" content="'+e(a['description'], quote=True)+'">'
    if len(languages) > 1:
        for key in ARTICLE_LOCALES:
            if key in languages:
                head += f'<link rel="alternate" hreflang="{ARTICLE_LOCALES[key]}" href="{BASE.rstrip("/")}{article_path(a, key)}">'
        head += f'<link rel="alternate" hreflang="x-default" href="{BASE.rstrip("/")}{article_path(a)}">'
    for attr, key, value in [
        ('property','og:site_name','AN-THAI Engineering'),
        ('property','og:locale',{'en':'en_TH','zh':'zh_CN','th':'th_TH'}[lang]),
        ('property','og:type','article'),
        ('property','og:title',a['title']),
        ('property','og:description',a['description']),
        ('property','og:url',url),
        ('property','og:image',image),
        ('property','og:image:alt',share_alt),
        ('name','twitter:card','summary_large_image'),
        ('name','twitter:title',a['title']),
        ('name','twitter:description',a['description']),
        ('name','twitter:image',image),
        ('name','twitter:image:alt',share_alt)
    ]:
        head += '<meta '+attr+'="'+key+'" content="'+e(value, quote=True)+'">'
    head += '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph}, ensure_ascii=False).replace('<','\\u003c')+'</script>'
    return shell.replace('</head>', head+'</head>')

def derive_units(a):
    raw_units = a.get('units')
    if isinstance(raw_units, list) and raw_units:
        return ' '.join(str(u).strip() for u in raw_units if str(u).strip())
    if isinstance(raw_units, str) and raw_units.strip():
        return raw_units.strip()
    route = a.get('cta_route', 'engineering')
    return {
        'engineering': 'testing',
        'steel': 'steel',
        'powder': 'powder',
        'instruments': 'instruments',
        'data-center': 'data-center',
    }.get(route, 'testing')


def _load_updates_helpers():
    import importlib.util
    upd_path = Path(__file__).resolve().parent / 'build-updates.py'
    if not upd_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location('build_updates_shared', upd_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_SHARED_UPDATES_MOD = _load_updates_helpers()

UNIT_LABELS = _SHARED_UPDATES_MOD.UNIT_LABELS if _SHARED_UPDATES_MOD else {
    'en': {'testing': 'Testing & Engineering', 'steel': 'Steel Structures', 'powder': 'Cement & Mining', 'instruments': 'Instruments', 'data-center': 'Data Centers'},
    'zh': {'testing': '工程检测', 'steel': '钢结构', 'powder': '水泥矿山', 'instruments': '检测仪器', 'data-center': '数据中心'},
    'th': {'testing': 'ทดสอบวิศวกรรม', 'steel': 'โครงสร้างเหล็ก', 'powder': 'ปูนซีเมนต์และเหมือง', 'instruments': 'เครื่องมือทดสอบ', 'data-center': 'ดาต้าเซ็นเตอร์'},
}

ORIG_BADGE = _SHARED_UPDATES_MOD.ORIG_BADGE if _SHARED_UPDATES_MOD else {'en': '', 'zh': '英文原稿', 'th': 'ต้นฉบับ EN'}


def orig_badge_html(lang, is_fully_localized):
    if _SHARED_UPDATES_MOD:
        return _SHARED_UPDATES_MOD.orig_badge_html(lang, is_fully_localized)
    lbl = ORIG_BADGE.get(lang, '')
    if not lbl or is_fully_localized:
        return ''
    return f'<span class="d2-orig">{e(lbl)}</span>'


def load_updates_for_discover():
    """Verified, published updates (shared loader/validation with build-updates.py)."""
    if _SHARED_UPDATES_MOD is None or not (ROOT / 'content' / 'updates.json').is_file():
        return [], None
    return _SHARED_UPDATES_MOD.load_verified_updates(), _SHARED_UPDATES_MOD


UPDATE_UI = {
    'en': {'type': 'Update', 'read': 'Read update'},
    'zh': {'type': '动态', 'read': '阅读动态'},
    'th': {'type': 'อัปเดต', 'read': 'อ่านรายละเอียด'},
}


UPDATE_THUMBS = {
    'data-center': (
        '/assets/images/data-centers/campus/dc-campus-hero-4x3-640.webp',
        640,
        480,
        {
            'en': 'Illustrative data center campus infrastructure view',
            'zh': '数据中心园区基础设施示意视图',
            'th': 'ภาพจำลองโครงสร้างพื้นฐานศูนย์ข้อมูล',
        },
    ),
    'steel': (
        '/assets/images/steel/steel-hero-photo-small.webp',
        640,
        427,
        {
            'en': 'Structural steel column frames and crane girders',
            'zh': '工业厂房钢柱框架与吊车梁',
            'th': 'โครงเสาเหล็กอุตสาหกรรมและคานเครน',
        },
    ),
    'instruments': (
        '/assets/images/enrichment/pit-sensor-on-pile-head.webp', 302, 318,
        {'en':'Low-strain integrity sensor at a prepared pile head', 'zh':'桩头低应变完整性检测传感器', 'th':'หัววัดความสมบูรณ์ของเสาเข็มที่หัวเสาเข็ม'},
    ),
    'powder': (
        '/assets/images/enrichment/roller-press-hall-small.webp',
        420,
        386,
        {
            'en': 'High-pressure roller press grinding unit',
            'zh': '高压辊压机粉磨机组',
            'th': 'ชุดบดอัดแรงดันสูงแบบลูกกลิ้งในโรงงานปูนซีเมนต์',
        },
    ),
    'testing': (
        '/assets/images/static-load-clean.webp',
        560,
        302,
        {
            'en': 'Static load reaction frame',
            'zh': '堆载法静载荷试验反力系统',
            'th': 'ระบบน้ำหนักกดทับสำหรับทดสอบเสาเข็มแบบสถิต',
        },
    ),
}

# Replace text-heavy poster covers on the Discover card grid with physical photo/schematic thumbnails
INSIGHT_CARD_THUMB_OVERRIDES = {}


def _thumb_alt(alt_map, lang):
    if isinstance(alt_map, dict):
        return alt_map.get(lang, alt_map.get('en', ''))
    return str(alt_map)


def illustration_badge(src, lang):
    if '/data-centers/' in src:
        label = {'en':'Rendering, not photo','zh':'效果图 · 非实景','th':'ภาพจำลอง ไม่ใช่ภาพถ่าย'}.get(lang,'Rendering, not photo')
    elif '/editorial/' in src and ('phc-section' in src or 'csl-brochure' in src):
        label = {'en':'Diagram','zh':'工程示意图','th':'ภาพประกอบทางวิศวกรรม'}.get(lang,'Diagram')
    else:
        return ''
    return '<span class="sr-feed-illustration-label">'+e(label)+'</span>'


def build_update_card(item, mod, lang='en'):
    ui = UPDATE_UI.get(lang, UPDATE_UI['en'])
    title, summary, _ = mod._localized_item_copy(item, lang)
    unit = item.get('unit') or mod.unit_from_route(item.get('cta_route', 'engineering'))
    unit_label = UNIT_LABELS.get(lang, UNIT_LABELS['en']).get(unit, item['category'])
    href = f'/updates/{item["slug"]}.html'
    kicker = ui['type'] + (' · ' + unit_label)
    loc_label, _ = mod.localize_location(item['location'], lang)
    orig = orig_badge_html(lang, False)
    thumb_src, tw, th, talt_map = UPDATE_THUMBS.get(unit, UPDATE_THUMBS['testing'])
    talt = _thumb_alt(talt_map, lang)
    return (
        f'<article class="insight-card" data-type="update" data-sr-feed-item data-sr-feed-kind="update" data-sr-feed-id="update:{e(item["slug"], quote=True)}" data-article-units="{e(unit, quote=True)}" data-update-id="{e(item["id"], quote=True)}" '
        f'data-search="{e((title + " " + summary + " " + kicker + " " + loc_label + " " + item["category"] + (" testing equipment" if unit == "instruments" else "")).lower(), quote=True)}">'
        f'<a class="insight-card__media" href="{href}" tabindex="-1" aria-hidden="true">'
        f'<img src="{thumb_src}" alt="{e(talt)}" width="{tw}" height="{th}" loading="lazy" decoding="async">'
        + illustration_badge(thumb_src, lang) +
        '</a>'
        '<div class="insight-card__body">'
        f'<div class="insight-card__meta">'
        f'<span>{e(kicker)}</span>'
        '<span class="insight-card__sep" aria-hidden="true">·</span>'
        f'<time datetime="{item["date"]}">{item["date"]}</time>'
        f'{orig}'
        '</div>'
        f'<h2 class="insight-card__title"><a href="{href}">{e(title)}</a></h2>'
        f'<p class="insight-card__desc">{e(summary)}</p>'
        f'<a class="insight-card__cta" href="{href}">{e(ui["read"])} <span aria-hidden="true">→</span></a>'
        '</div></article>'
    )


def build_cards(articles, lang='en', updates=None, updates_mod=None):
    cta = CTA_LABELS.get(lang, 'Read article')
    copy_suffix = '' if lang == 'en' else f'_{lang}'
    lang_badge = '' if lang == 'en' else ('<span class="lang-pill" style="margin-left:8px;font-size:11px;font-weight:600;background:var(--surface-alt);border:1px solid var(--line-soft);padding:2px 6px;border-radius:4px;">' + ('EN 英文原稿' if lang == 'zh' else 'EN ต้นฉบับ') + '</span>')
    cta_suffix = '' if lang == 'en' else (' (' + ('英文原稿' if lang == 'zh' else 'ต้นฉบับ EN') + ')')
    labels = UNIT_LABELS.get(lang, {})
    type_lbl = {'en': 'Technical insight', 'zh': '技术洞察', 'th': 'บทความเทคนิค'}.get(lang, 'Technical insight')
    cards = []
    dated = [(a['date'], 0, a) for a in articles] + [(u['date'], 1, u) for u in (updates or [])]
    dated.sort(key=lambda t: (t[0], -t[1]), reverse=True)
    for _d, kind, a in dated:
        if kind == 1:
            cards.append(build_update_card(a, updates_mod, lang))
            continue
        local = a.get('translations',{}).get(lang,{})
        dest = article_path(a,lang)
        title = local.get('title', a.get('title' + copy_suffix, a['title']))
        description = local.get('description', a.get('description' + copy_suffix, a['description']))
        units = derive_units(a)
        primary = units.split()[0] if units else 'testing'
        kicker = type_lbl + (' · ' + labels[primary] if labels.get(primary) else '')
        search_txt = (title + ' ' + description + ' ' + kicker).lower()
        override = INSIGHT_CARD_THUMB_OVERRIDES.get(a['slug'])
        if override:
            img_src, img_w, img_h, img_alt_map = override
            img_alt = _thumb_alt(img_alt_map, lang)
        else:
            thumb_src, img_alt, img_w, img_h = share_visual(a)
            img_src = '/' + thumb_src
        cards.append(
            f'<article class="insight-card" data-type="insight" data-sr-feed-item data-sr-feed-kind="insight" data-sr-feed-id="insight:{e(a["slug"], quote=True)}" data-article-units="{e(units, quote=True)}" data-search="{e(search_txt, quote=True)}">'
            f'<a class="insight-card__media" href="{dest}" tabindex="-1" aria-hidden="true">'
            f'<img src="{e(img_src, quote=True)}" alt="{e(img_alt)}" width="{img_w}" height="{img_h}" loading="lazy" decoding="async">'
            + illustration_badge(img_src, lang) +
            '</a>'
            '<div class="insight-card__body">'
            '<div class="insight-card__meta">'
            f'<time datetime="{a["date"]}">{a["date"]}</time>'
            '<span class="insight-card__sep" aria-hidden="true">·</span>'
            f'<span class="insight-card__author">{e(a["author"])}</span>'
            + (lang_badge if not local else '') +
            '</div>'
            f'<h2 class="insight-card__title"><a href="{dest}">{e(title)}</a></h2>'
            f'<p class="insight-card__desc">{e(description)}</p>'
            f'<a class="insight-card__cta" href="{dest}">{cta}{cta_suffix if not local else str()} <span aria-hidden="true">→</span></a>'
            '</div>'
            '</article>'
        )
    return ''.join(cards)


def build_latest_home_cards(articles, lang='en'):
    cta_map = {
        'en': 'Read Article →',
        'zh': '阅读文章（英文原稿）→',
        'th': 'อ่านบทความ (ต้นฉบับ EN) →',
    }
    cta = cta_map.get(lang, 'Read Article →')
    unit_labels = {
        'en': {'testing': '01 Testing & Engineering', 'steel': '02 Steel Structures', 'powder': '03 Cement & Mining', 'instruments': '04 Testing Equipment', 'data-center': 'Data Centers'},
        'zh': {'testing': '01 检测与工程', 'steel': '02 钢结构', 'powder': '03 水泥与矿山', 'instruments': '04 检测设备', 'data-center': '数据中心'},
        'th': {'testing': '01 ทดสอบและวิศวกรรม', 'steel': '02 โครงสร้างเหล็ก', 'powder': '03 ปูนซีเมนต์และเหมือง', 'instruments': '04 เครื่องมือทดสอบ', 'data-center': 'ดาต้าเซ็นเตอร์'},
    }.get(lang, {})
    copy_suffix = '' if lang == 'en' else f'_{lang}'
    cards = []
    for a in articles[:3]:
        units = derive_units(a)
        primary_unit = units.split()[0] if units else 'testing'
        unit_label = unit_labels.get(primary_unit, '01 Testing & Engineering')
        local = a.get('translations',{}).get(lang,{})
        dest = article_path(a,lang)
        title = local.get('title', a.get('title' + copy_suffix, a['title']))
        description = local.get('description', a.get('description' + copy_suffix, a['description']))
        thumb_src, thumb_alt, thumb_w, thumb_h = share_visual(a) if a.get('image') else ('', '', 0, 0)
        card_cta = (CTA_LABELS[lang]+' →') if local else cta
        label_attr = '' if local else 'data-i18n="insReadOrig"'
        m_thumb = (
            f'<a class="m-ins-thumb" href="{dest}" tabindex="-1" aria-hidden="true">'
            f'<img src="/{e(thumb_src)}" alt="{e(thumb_alt)}" width="{thumb_w}" height="{thumb_h}" loading="lazy" decoding="async"></a>'
            if a.get('image') else ''
        )
        cards.append(
            f'<article class="insight-card" data-article-unit="{e(primary_unit, quote=True)}">'
            f'{m_thumb}'
            '<div>'
            f'<div class="insight-meta"><span>{unit_label}</span><span>{a["date"]}</span></div>'
            f'<h3 class="h3" style="margin-top:6px;">{e(title)}</h3>'
            f'<p class="muted" style="margin-top:6px;font-size:12px;">{e(description)}</p>'
            '</div>'
            f'<a href="{dest}" class="unit-link" {label_attr}>{card_cta}</a>'
            '</article>'
        )
    return '<div class="grid-3">' + ''.join(cards) + '</div>'


def _load_i18n_dict():
    p = ROOT / 'assets/js/i18n-data.js'
    if not p.is_file():
        return {}
    raw = p.read_text(encoding='utf-8')
    if 'window.ANTHAI_I18N =' not in raw:
        return {}
    try:
        return json.loads(raw.split('window.ANTHAI_I18N =', 1)[1].rstrip(';\n '))
    except Exception:
        return {}


def _localize_insights_subdir(base_html, lang, i18n):
    lang_code = {'en': 'en', 'zh': 'zh-CN', 'th': 'th'}[lang]
    lang_upper = {'en': 'EN', 'zh': 'ZH', 'th': 'TH'}[lang]
    canon = f'{BASE}insights/' if lang == 'en' else f'{BASE}{lang}/insights/'
    alt_links = (
        f'<link rel="alternate" hreflang="en" href="{BASE}insights/" />'
        f'<link rel="alternate" hreflang="zh-CN" href="{BASE}zh/insights/" />'
        f'<link rel="alternate" hreflang="th" href="{BASE}th/insights/" />'
        f'<link rel="alternate" hreflang="x-default" href="{BASE}insights/" />'
    )
    out = re.sub(r'<html lang="[^"]*">', f'<html lang="{lang_code}">', base_html, count=1)
    out = re.sub(r'<link rel="alternate"[^>]*>\s*', '', out)
    out = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', f'<link rel="canonical" href="{canon}" />\n  {alt_links}', out, count=1)
    out = re.sub(r'<meta property="og:url" content="[^"]*"\s*/?>', f'<meta property="og:url" content="{canon}" />', out, count=1)
    out = out.replace('../assets/', '/assets/').replace('./assets/', '/assets/')
    if lang != 'en':
        for slug in ['index', 'testing', 'data-centers', 'steel-procurement', 'cement-mining-equipment', 'powder-equipment', 'testing-instruments', 'brochures', 'about', 'contact']:
            out = out.replace(f'href="../{slug}.html', f'href="/{lang}/{slug}.html')
            out = out.replace(f'href="/{slug}.html', f'href="/{lang}/{slug}.html')
        out = out.replace('href="../updates/index.html"', f'href="/{lang}/updates/index.html"')
        out = out.replace('href="/updates/index.html"', f'href="/{lang}/updates/index.html"')
        out = out.replace('href="../cases/index.html"', f'href="/{lang}/cases/index.html"')
        out = out.replace('href="../insights/index.html"', f'href="/{lang}/insights/index.html"')
        out = out.replace('href="/cases/index.html"', f'href="/{lang}/cases/index.html"')
        out = out.replace('href="/insights/index.html"', f'href="/{lang}/insights/index.html"')

        loc_meta = {
            'zh': {
                'title': '工程技术洞察 | 安泰工程 AN-THAI Engineering',
                'desc': '安泰工程实用技术洞察：泰国桩基检测、数据中心基础设施、钢结构采购合规、水泥矿山粉磨与检测仪器选型指南。',
            },
            'th': {
                'title': 'บทความและข้อมูลเชิงลึกทางวิศวกรรม | AN-THAI Engineering',
                'desc': 'คู่มือวิศวกรรมภาคปฏิบัติจาก AN-THAI: การทดสอบเสาเข็ม ดาต้าเซ็นเตอร์ การจัดหาเหล็กโครงสร้าง เครื่องจักรซีเมนต์-เหมือง และเครื่องมือทดสอบ',
            },
        }.get(lang)
        if loc_meta:
            out = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(loc_meta["title"])}</title>', out, count=1)
            out = re.sub(r'<meta name="description" content="[^"]*"\s*/?>', f'<meta name="description" content="{e(loc_meta["desc"], quote=True)}" />', out, count=1)
            out = re.sub(r'<meta property="og:title" content="[^"]*"\s*/?>', f'<meta property="og:title" content="{e(loc_meta["title"], quote=True)}" />', out, count=1)
            out = re.sub(r'<meta property="og:description" content="[^"]*"\s*/?>', f'<meta property="og:description" content="{e(loc_meta["desc"], quote=True)}" />', out, count=1)
            out = re.sub(r'<meta name="twitter:title" content="[^"]*"\s*/?>', f'<meta name="twitter:title" content="{e(loc_meta["title"], quote=True)}" />', out, count=1)
            out = re.sub(r'<meta name="twitter:description" content="[^"]*"\s*/?>', f'<meta name="twitter:description" content="{e(loc_meta["desc"], quote=True)}" />', out, count=1)
    else:
        out = out.replace('href="../', 'href="/')

    lang_btns = ''.join(
        f'<a href="{"/insights/index.html" if l == "en" else f"/{l}/insights/index.html"}" class="lang-btn" data-language="{l}" data-lang="{lu}" lang="{lc}" hreflang="{lc}"'
        + (' aria-current="true" aria-pressed="true"' if l == lang else ' aria-pressed="false"')
        + f'>{lbl}</a>'
        for l, lc, lu, lbl in [('en', 'en', 'EN', 'EN'), ('zh', 'zh-CN', 'ZH', '中文'), ('th', 'th', 'TH', 'ไทย')]
    )
    lang_label = {'en': 'Language', 'zh': '语言', 'th': 'ภาษา'}[lang]
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', f'<nav class="lang-switch" aria-label="{lang_label}">{lang_btns}</nav>', out, flags=re.S)

    trans = i18n.get(lang_upper, {})
    if trans and lang != 'en':
        def _repl_i18n(m):
            before, key, after, inner = m.group(1), m.group(2), m.group(3), m.group(4)
            if key in trans:
                return f'{before}{key}{after}>{e(trans[key], quote=False)}<'
            return m.group(0)
        out = re.sub(r'(<[^>]*\bdata-i18n=")([^"]+)("[^>]*)>([^<]*)<', _repl_i18n, out)
    return out


def generate():
    dist = ROOT/'dist'
    articles = load_articles(ROOT/'content/insights')
    target = dist/'insights'
    target.mkdir(exist_ok=True)
    root_insights = ROOT/'insights'
    root_insights.mkdir(exist_ok=True)
    shell = (dist/'insights.html').read_text(encoding='utf-8') if (dist/'insights.html').is_file() else (ROOT/'insights.html').read_text(encoding='utf-8')
    sitemap = (dist/'sitemap.xml').read_text(encoding='utf-8') if (dist/'sitemap.xml').is_file() else (ROOT/'sitemap.xml').read_text(encoding='utf-8')
    llms = ((dist/'llms.txt').read_text(encoding='utf-8') if (dist/'llms.txt').is_file() else (ROOT/'llms.txt').read_text(encoding='utf-8'))+'\n## Insights\n\n- '+BASE+'insights/\n'
    for a in articles:
        rendered = render(a, articles, shell)
        rendered = re.sub(r"(?m)^[ \t]+$", "", rendered)
        (target/(a['slug']+'.html')).write_text(rendered, encoding='utf-8')
        (root_insights/(a['slug']+'.html')).write_text(rendered, encoding='utf-8')
        url = BASE+'insights/'+a['slug']+'.html'
        if url not in sitemap:
            sitemap = sitemap.replace('</urlset>', '<url><loc>'+url+'</loc><lastmod>'+a['date']+'</lastmod></url>\n</urlset>')
        llms += '- ['+a['title']+']('+url+')\n'

    for a in articles:
        for lang in a.get('translations', {}):
            local_shell = dist/lang/'insights.html'
            assert local_shell.is_file(), f'Missing localized shell for {lang}'
            target_page = dist/article_path(a,lang).lstrip('/')
            target_page.parent.mkdir(parents=True, exist_ok=True)
            target_page.write_text(render(a,articles,local_shell.read_text(encoding='utf-8'),lang),encoding='utf-8')
            lang_url = BASE.rstrip('/')+article_path(a,lang)
            if lang_url not in sitemap:
                sitemap = sitemap.replace('</urlset>', f'<url><loc>{lang_url}</loc><lastmod>{a["date"]}</lastmod></url></urlset>')
    i18n = _load_i18n_dict()
    for l_sub, shell_page, p_sub in [
        ('en', dist/'insights.html', dist/'insights/index.html'),
        ('zh', dist/'zh/insights.html', dist/'zh/insights/index.html'),
        ('th', dist/'th/insights.html', dist/'th/insights/index.html'),
    ]:
        if shell_page.exists():
            p_sub.parent.mkdir(parents=True, exist_ok=True)
            p_sub.write_text(_localize_insights_subdir(shell_page.read_text(encoding='utf-8'), l_sub, i18n), encoding='utf-8')

    updates, updates_mod = load_updates_for_discover()
    if articles:
        for page, lang in [
            (dist/'insights.html', 'en'), (dist/'insights/index.html', 'en'),
            (dist/'th/insights.html', 'th'), (dist/'th/insights/index.html', 'th'),
            (dist/'zh/insights.html', 'zh'), (dist/'zh/insights/index.html', 'zh'),
        ]:
            if page.exists():
                html = page.read_text(encoding='utf-8')
                assert '<!-- insights:start -->' in html and '<!-- insights:end -->' in html, f'Missing insights markers in {page}'
                cards_block = '<!-- insights:start -->\n        <div class="insights-grid" data-sr-feed data-sr-feed-layout="cards">' + build_cards(articles, lang=lang, updates=updates, updates_mod=updates_mod) + '</div>\n        <!-- insights:end -->'
                page.write_text(re.sub(r'<!-- insights:start -->.*?<!-- insights:end -->', lambda _: cards_block, html, flags=re.S), encoding='utf-8')

        # Update Homepage Latest Insights blocks in dist/ (top 3 newest articles across EN/ZH/TH)
        for home_path, lang in [
            (dist/'index.html', 'en'), (dist/'zh/index.html', 'zh'), (dist/'th/index.html', 'th'),
        ]:
            if home_path.exists():
                home_html = home_path.read_text(encoding='utf-8')
                if '<!-- latest-insights:start -->' in home_html:
                    latest_block = '<!-- latest-insights:start -->\n        ' + build_latest_home_cards(articles, lang=lang) + '\n        <!-- latest-insights:end -->'
                    home_path.write_text(re.sub(r'<!-- latest-insights:start -->.*?<!-- latest-insights:end -->', lambda _: latest_block, home_html, flags=re.S), encoding='utf-8')

    if (dist/'insights/index.html').is_file():
        (root_insights/'index.html').write_text((dist/'insights/index.html').read_text(encoding='utf-8'), encoding='utf-8')

    if (dist/'sitemap.xml').is_file(): (dist/'sitemap.xml').write_text(sitemap, encoding='utf-8')
    if (dist/'llms.txt').is_file(): (dist/'llms.txt').write_text(llms, encoding='utf-8')
    locs = {x.text for x in ET.fromstring(sitemap).iter() if x.tag.endswith('}loc')}
    for a in articles:
        for key in ('en', *a.get('translations', {})):
            assert BASE.rstrip('/')+article_path(a,key) in locs
    assert not (dist/'drafts').exists(), 'Drafts must never be packaged'
    print(f'PASS: {len(articles)} published articles: image, visual contract, description and sitemap checks; drafts excluded')

if __name__ == '__main__': generate()
