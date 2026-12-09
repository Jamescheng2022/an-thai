"""Compile verified published Updates JSON entries into static HTML under dist/updates/, updates/, and homepage #latestUpdates."""
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import posixpath
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'
e = escape

CTA_ROUTES = {'engineering', 'steel', 'powder', 'instruments', 'data-center'}

UNIT_LABELS = {
    'en': {'testing': 'Testing & Engineering', 'steel': 'Steel Structures', 'powder': 'Cement & Mining', 'instruments': 'Instruments', 'data-center': 'Data Centers'},
    'zh': {'testing': '工程检测', 'steel': '钢结构', 'powder': '水泥矿山', 'instruments': '检测仪器', 'data-center': '数据中心'},
    'th': {'testing': 'ทดสอบวิศวกรรม', 'steel': 'โครงสร้างเหล็ก', 'powder': 'ปูนซีเมนต์และเหมือง', 'instruments': 'เครื่องมือทดสอบ', 'data-center': 'ดาต้าเซ็นเตอร์'},
}

ORIG_BADGE = {
    'en': '',
    'zh': '英文原稿',
    'th': 'ต้นฉบับ EN',
}

CATEGORY_LABELS = {
    'zh': {'Data Centers': '数据中心', 'Steel Structures': '钢结构', 'Testing Equipment': '检测设备', 'Cement & Mining': '水泥与矿山'},
    'th': {'Data Centers': 'ดาต้าเซ็นเตอร์', 'Steel Structures': 'โครงสร้างเหล็ก', 'Testing Equipment': 'เครื่องมือทดสอบ', 'Cement & Mining': 'ปูนซีเมนต์และเหมือง'},
}


def localize_category(raw_category, lang):
    return CATEGORY_LABELS.get(lang, {}).get(raw_category, raw_category)


LOCATION_LABELS = {
    'zh': {'Bangkok & EEC': '曼谷及 EEC'},
    'th': {'Bangkok & EEC': 'กรุงเทพฯ และ EEC'},
}


def localize_location(raw_location, lang):
    if lang == 'en':
        return raw_location, True
    mapped = LOCATION_LABELS.get(lang, {}).get(raw_location)
    if mapped:
        return mapped, True
    return raw_location, False


def orig_badge_html(lang, is_fully_localized):
    lbl = ORIG_BADGE.get(lang, '')
    if not lbl or is_fully_localized:
        return ''
    return f'<span class="d2-orig">{e(lbl)}</span>'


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


def resolve_evidence_url(raw_url, published_brochures):
    assert isinstance(raw_url, str) and raw_url.strip(), 'Empty evidence URL/path'
    decoded_raw = unquote(raw_url)
    if '\\' in raw_url or '\\' in decoded_raw:
        raise AssertionError(f'Backslash disallowed in evidence URL: {raw_url}')
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in raw_url):
        raise AssertionError(f'Whitespace/control character disallowed in evidence URL: {raw_url}')
    if '..' in decoded_raw.split('/') or '..' in Path(decoded_raw.split('?', 1)[0]).parts:
        raise AssertionError(f'Path traversal disallowed in evidence URL: {raw_url}')

    if raw_url.startswith('https://'):
        assert valid_https_reference(raw_url), f'Invalid HTTPS evidence URL: {raw_url}'
        return raw_url

    assert raw_url.startswith('/') and not raw_url.startswith('//'), (
        f'Local evidence path must start with a single "/": {raw_url}'
    )
    parts = urlsplit(raw_url)
    assert not parts.scheme and not parts.netloc, f'Unexpected scheme or network host in local evidence path: {raw_url}'

    decoded_path = unquote(parts.path)
    norm_path = posixpath.normpath('/' + decoded_path.lstrip('/')).lstrip('/')
    assert norm_path != '..' and not norm_path.startswith('../'), f'Path traversal disallowed: {raw_url}'

    if norm_path == 'brochures.html' and parts.query:
        for param in parts.query.split('&'):
            if param.startswith('doc='):
                doc_id = param.split('=', 1)[1]
                assert doc_id in published_brochures, f'Evidence references unpublished or missing brochure doc={doc_id}'

    # Validate strictly against files actually emitted in dist/
    public_prefixes = ('assets/', 'insights/', 'updates/')
    public_root_pages = {
        '', 'index.html', 'testing.html', 'data-centers.html', 'steel-procurement.html',
        'cement-mining-equipment.html', 'testing-instruments.html', 'brochures.html',
        'about.html', 'contact.html',
    }
    sub_norm = (norm_path.rstrip('/') + '/index.html') if (norm_path.endswith('/') or not norm_path) else norm_path
    is_allowed_public = (
        norm_path in public_root_pages
        or any(norm_path.startswith(p) for p in public_prefixes)
    )
    assert is_allowed_public, f'Evidence path must target an emitted public route (not repo-internal files): {raw_url}'

    dist_root = ROOT / 'dist'
    if (dist_root / sub_norm).is_file():
        return raw_url
    raise AssertionError(f'Evidence path does not resolve to an emitted public file: {raw_url}')


def load_published_brochure_ids():
    cfg_path = ROOT / 'assets' / 'data' / 'brochures.json'
    if not cfg_path.is_file():
        return set()
    data = json.loads(cfg_path.read_text(encoding='utf-8'))
    return {b['id'] for b in data.get('brochures', []) if b and b.get('published') is True and b.get('id')}


def load_verified_updates():
    cfg_path = ROOT / 'content' / 'updates.json'
    data = json.loads(cfg_path.read_text(encoding='utf-8'))
    items = data.get('items', [])
    published_brochures = load_published_brochure_ids()
    published = []
    seen_slugs = set()

    for idx, item in enumerate(items):
        if item.get('status') != 'published':
            continue
        assert item.get('verified') is True, f'Published update {item.get("id")} must have verified=true'
        uid = item.get('id')
        slug = item.get('slug')
        assert isinstance(uid, str) and uid.strip(), f'Missing id at index {idx}'
        assert isinstance(slug, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug), f'Invalid slug for {uid}: {slug}'
        assert slug != 'index' and slug not in seen_slugs, f'Duplicate or reserved slug: {slug}'
        seen_slugs.add(slug)

        date.fromisoformat(item.get('date', ''))
        for key in ('title', 'summary', 'location', 'category'):
            assert isinstance(item.get(key), str) and item[key].strip(), f'{uid}: missing {key}'
        assert len(item['summary']) <= 160, f'{uid}: summary exceeds 160 chars ({len(item["summary"])})'

        body = item.get('body')
        assert isinstance(body, list) and body and all(isinstance(p, str) and p.strip() for p in body), f'{uid}: invalid body paragraphs'

        ev = item.get('evidence')
        assert isinstance(ev, list) and ev, f'{uid}: published update requires non-empty verified evidence list'
        for entry in ev:
            assert isinstance(entry, dict), f'{uid}: evidence entry must be object'
            assert isinstance(entry.get('label'), str) and entry['label'].strip(), f'{uid}: missing evidence label'
            resolve_evidence_url(entry.get('url'), published_brochures)

        route = item.get('cta_route', 'engineering')
        assert route in CTA_ROUTES, f'{uid}: invalid cta_route {route}'

        translations = item.get('translations') or {}
        for lang_key, tr in translations.items():
            assert lang_key in ('zh', 'th'), f'{uid}: unexpected translation locale {lang_key}'
            if isinstance(tr, dict) and tr.get('reviewed') is True:
                for tkey in ('title', 'summary'):
                    assert isinstance(tr.get(tkey), str) and tr[tkey].strip(), f'{uid}/{lang_key}: missing {tkey}'
                assert len(tr['summary']) <= 160, f'{uid}/{lang_key}: translated summary exceeds 160 chars'
                if 'body' in tr:
                    assert isinstance(tr['body'], list) and tr['body'] and all(isinstance(p, str) and p.strip() for p in tr['body'])

        published.append(item)

    return sorted(published, key=lambda x: (x['date'], x['slug']), reverse=True)


def unit_from_route(route):
    return {
        'engineering': 'testing',
        'steel': 'steel',
        'powder': 'powder',
        'instruments': 'instruments',
        'data-center': 'data-center',
    }.get(route, 'testing')


def target_key_from_route(route):
    return 'data-centers' if route == 'data-center' else route


def _prepare_shell(lang='en'):
    dist = ROOT / 'dist'
    base_name = 'insights.html'
    shell_path = dist / (f'{lang}/{base_name}' if lang != 'en' else base_name)
    if not shell_path.is_file():
        shell_path = ROOT / base_name
    shell = shell_path.read_text(encoding='utf-8')
    shell = shell.replace('../assets/', '/assets/').replace('./assets/', '/assets/')
    return shell


def _update_href_prefix(lang):
    return '/updates/' if lang == 'en' else f'/{lang}/updates/'


def render_update_detail(item, all_items, shell_en):
    slug = item['slug']
    url = f'{BASE}updates/{slug}.html'
    route = item.get('cta_route', 'engineering')
    unit = item.get('unit') or unit_from_route(route)
    cta_href = '/contact.html?ref=data-center&type=data-center#enquiry-form' if route == 'data-center' else f'/contact.html?type={route}#enquiry-form'
    cta_label = item.get('cta_label') or 'Discuss Technical Scope'
    cta_note = item.get('cta_note') or 'Share drawings, test schedules, or tender packages with AN-THAI for scoped engineering feedback.'

    body_html = ''.join(f'<p>{e(p)}</p>' for p in item['body'])
    ev_items = ''.join(
        f'<li><a href="{e(ev["url"], quote=True)}"'
        + (' target="_blank" rel="noopener noreferrer"' if ev['url'].startswith('https://') else '')
        + f'>{e(ev["label"])}</a></li>'
        for ev in item['evidence']
    )
    evidence_html = f'<section class="insight-section"><h2>Verified References & Documentation</h2><ul class="insight-source-links">{ev_items}</ul></section>'

    related = [x for x in all_items if x['slug'] != slug][:3]
    related_html = (
        '<ul class="insight-related-list">'
        + ''.join(
            f'<li><a href="/updates/{e(x["slug"], quote=True)}.html"><span>{e(x["title"])}</span><span class="arrow" aria-hidden="true">→</span></a></li>'
            for x in related
        )
        + '</ul>'
    ) if related else '<p><a class="arrow-link" href="/updates/index.html">Browse all Updates <span>→</span></a></p>'

    tpl = (ROOT / 'templates' / 'update.html').read_text(encoding='utf-8')
    values = {
        'home_label': 'Home',
        'updates_index_href': '/updates/index.html',
        'updates_label': 'Updates',
        'eyebrow': e(f'AN-THAI Verified Update · {item["category"]}'),
        'title': e(item['title']),
        'location': e(item['location']),
        'date': e(item['date']),
        'summary': e(item['summary']),
        'body_html': body_html,
        'evidence_html': evidence_html,
        'more_updates_label': 'More verified updates',
        'related_html': related_html,
        'cta_eyebrow': 'Engineering Discussion',
        'cta_heading': 'Discuss your project',
        'cta_note': e(cta_note),
        'cta_href': e(cta_href, quote=True),
        'cta_label': e(cta_label),
        'slug': e(slug, quote=True),
        'unit': e(unit, quote=True),
        'cta_target_key': e(target_key_from_route(route), quote=True),
    }
    main_html = tpl
    for k, v in values.items():
        main_html = main_html.replace('{{' + k + '}}', v)

    out = re.sub(r'<main.*?</main>', lambda _: main_html, shell_en, flags=re.S)
    out = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(item["title"])} | AN-THAI Engineering</title>', out)
    out = re.sub(r'<link rel="alternate"[^>]*>\s*', '', out)
    out = re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>', '', out)
    out = re.sub(r'<link rel="canonical"[^>]*>', '', out)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)

    lang_nav = (
        '<nav class="lang-switch" aria-label="Language">'
        f'<a href="/updates/{e(slug, quote=True)}.html" class="lang-btn" data-language="en" data-lang="EN" lang="en" hreflang="en" aria-current="true" aria-pressed="true">EN</a>'
        '<a href="/zh/updates/index.html" class="lang-btn" data-language="zh" data-lang="ZH" lang="zh-CN" hreflang="zh-CN" aria-pressed="false">中文</a>'
        '<a href="/th/updates/index.html" class="lang-btn" data-language="th" data-lang="TH" lang="th" hreflang="th" aria-pressed="false">ไทย</a>'
        '</nav>'
    )
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: lang_nav, out, flags=re.S)

    graph = [
        {
            '@type': 'Article',
            'headline': item['title'],
            'description': item['summary'],
            'datePublished': item['date'],
            'author': {'@type': 'Organization', 'name': 'AN-THAI Engineering Company Limited'},
            'publisher': {'@type': 'Organization', 'name': 'AN-THAI Engineering Company Limited'},
            'mainEntityOfPage': url,
            'inLanguage': 'en',
        },
        {
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
                {'@type': 'ListItem', 'position': 2, 'name': 'Updates', 'item': BASE + 'updates/'},
                {'@type': 'ListItem', 'position': 3, 'name': item['title'], 'item': url},
            ],
        },
    ]

    head_meta = (
        f'<link rel="canonical" href="{url}">'
        f'<meta name="description" content="{e(item["summary"], quote=True)}">'
        '<meta property="og:site_name" content="AN-THAI Engineering">'
        '<meta property="og:locale" content="en_TH">'
        '<meta property="og:type" content="article">'
        f'<meta property="og:title" content="{e(item["title"], quote=True)}">'
        f'<meta property="og:description" content="{e(item["summary"], quote=True)}">'
        f'<meta property="og:url" content="{url}">'
        '<meta name="twitter:card" content="summary">'
        f'<meta name="twitter:title" content="{e(item["title"], quote=True)}">'
        f'<meta name="twitter:description" content="{e(item["summary"], quote=True)}">'
        '<script type="application/ld+json">'
        + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
        + '</script>'
    )
    return out.replace('</head>', head_meta + '</head>')


def _localized_item_copy(item, lang):
    if lang == 'en':
        return item['title'], item['summary'], False
    tr = (item.get('translations') or {}).get(lang)
    if isinstance(tr, dict) and tr.get('reviewed') is True:
        return tr['title'], tr['summary'], True
    return item['title'], item['summary'], False


def render_updates_index(items, lang, shell):
    canon = f'{BASE}updates/' if lang == 'en' else f'{BASE}{lang}/updates/'
    lang_code = {'en': 'en', 'zh': 'zh-CN', 'th': 'th'}[lang]
    ui = {
        'en': {
            'title': 'Technical & Operations Updates | AN-THAI Engineering',
            'desc': 'Verified capability releases, bilingual technical brochures, statutory engineering updates, and buyer resources from AN-THAI Engineering Thailand.',
            'h1': 'Verified Technical & Operations Updates',
            'lead': 'Published releases verified against AN-THAI technical documentation, engineering brochures, and licensed Thailand workflows.',
            'read': 'Read update →',
            'orig_badge': '',
        },
        'zh': {
            'title': '技术与运营动态 | 安泰工程 AN-THAI Engineering',
            'desc': '安泰工程已核验的能力发布、双语技术手册、泰国工程许可规范及采购核查资料汇总。',
            'h1': '已核验技术与运营动态',
            'lead': '汇总经核验的安泰工程能力发布、多语种技术手册更新、泰国合规流程及工程参考资料。',
            'read': '阅读详情 →',
            'orig_badge': ' (英文原稿)',
        },
        'th': {
            'title': 'อัปเดตทางเทคนิคและการดำเนินงาน | AN-THAI Engineering',
            'desc': 'ข่าวสารทางเทคนิค คู่มือวิศวกรรมสองภาษา มาตรฐานใบอนุญาตไทย และเอกสารอ้างอิงที่ตรวจสอบแล้วจาก AN-THAI Engineering',
            'h1': 'อัปเดตทางเทคนิคและการดำเนินงานที่ตรวจสอบแล้ว',
            'lead': 'รวมประกาศความพร้อมทางวิศวกรรม คู่มือเทคนิค และรายการตรวจสอบสำหรับโครงการในประเทศไทยที่ผ่านการตรวจสอบแล้ว',
            'read': 'อ่านรายละเอียด →',
            'orig_badge': ' (EN)',
        },
    }[lang]

    cards = []
    for item in items:
        title, summary, is_translated = _localized_item_copy(item, lang)
        read_lbl = ui['read'] if (is_translated or lang == 'en') else (ui['read'].replace(' →', '') + ui['orig_badge'] + ' →')
        cards.append(
            '<article class="insight-card" data-update-id="' + e(item['id'], quote=True) + '">'
            '<div class="insight-card__body">'
            '<div class="insight-card__meta">'
            f'<time datetime="{item["date"]}">{item["date"]}</time>'
            '<span class="insight-card__sep" aria-hidden="true">·</span>'
            f'<span>{e(item["location"])}</span>'
            '<span class="insight-card__sep" aria-hidden="true">·</span>'
            f'<span>{e(localize_category(item["category"], lang))}</span>'
            '</div>'
            f'<h2 class="insight-card__title"><a href="/updates/{e(item["slug"], quote=True)}.html">{e(title)}</a></h2>'
            f'<p class="insight-card__desc">{e(summary)}</p>'
            f'<a class="insight-card__cta" href="/updates/{e(item["slug"], quote=True)}.html">{e(read_lbl)}</a>'
            '</div></article>'
        )

    main_html = (
        '<main id="main-content">'
        '<section class="page-hero"><div class="container">'
        '<div class="eyebrow">AN-THAI Operations Log</div>'
        f'<h1 class="h1">{e(ui["h1"])}</h1>'
        f'<p class="lead">{e(ui["lead"])}</p>'
        '</div></section>'
        '<section class="section"><div class="container">'
        '<div class="insights-grid">' + ''.join(cards) + '</div>'
        '</div></section>'
        '</main>'
    )

    out = re.sub(r'<html lang="[^"]*">', f'<html lang="{lang_code}">', shell, count=1)
    out = re.sub(r'<main.*?</main>', lambda _: main_html, out, flags=re.S)
    out = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(ui["title"])}</title>', out)
    out = re.sub(r'<link rel="alternate"[^>]*>\s*', '', out)
    out = re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>', '', out)
    out = re.sub(r'<link rel="canonical"[^>]*>', '', out)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)

    lang_nav = (
        '<nav class="lang-switch" aria-label="Language">'
        f'<a href="/updates/index.html" class="lang-btn" data-language="en" data-lang="EN" lang="en" hreflang="en"' + (' aria-current="true" aria-pressed="true"' if lang == 'en' else ' aria-pressed="false"') + '>EN</a>'
        f'<a href="/zh/updates/index.html" class="lang-btn" data-language="zh" data-lang="ZH" lang="zh-CN" hreflang="zh-CN"' + (' aria-current="true" aria-pressed="true"' if lang == 'zh' else ' aria-pressed="false"') + '>中文</a>'
        f'<a href="/th/updates/index.html" class="lang-btn" data-language="th" data-lang="TH" lang="th" hreflang="th"' + (' aria-current="true" aria-pressed="true"' if lang == 'th' else ' aria-pressed="false"') + '>ไทย</a>'
        '</nav>'
    )
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: lang_nav, out, flags=re.S)

    alt_links = (
        f'<link rel="alternate" hreflang="en" href="{BASE}updates/" />'
        f'<link rel="alternate" hreflang="zh-CN" href="{BASE}zh/updates/" />'
        f'<link rel="alternate" hreflang="th" href="{BASE}th/updates/" />'
        f'<link rel="alternate" hreflang="x-default" href="{BASE}updates/" />'
    )
    graph = [
        {
            '@type': 'CollectionPage',
            'name': ui['h1'],
            'description': ui['desc'],
            'url': canon,
            'inLanguage': lang_code,
        },
        {
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': {'en': 'Home', 'zh': '首页', 'th': 'หน้าแรก'}[lang], 'item': BASE if lang == 'en' else f'{BASE}{lang}/'},
                {'@type': 'ListItem', 'position': 2, 'name': {'en': 'Updates', 'zh': '技术动态', 'th': 'อัปเดต'}[lang], 'item': canon},
            ],
        },
    ]
    head_meta = (
        f'<link rel="canonical" href="{canon}">\n  {alt_links}'
        f'<meta name="description" content="{e(ui["desc"], quote=True)}">'
        '<meta property="og:site_name" content="AN-THAI Engineering">'
        f'<meta property="og:title" content="{e(ui["title"], quote=True)}">'
        f'<meta property="og:description" content="{e(ui["desc"], quote=True)}">'
        f'<meta property="og:url" content="{canon}">'
        '<meta name="twitter:card" content="summary">'
        f'<meta name="twitter:title" content="{e(ui["title"], quote=True)}">'
        f'<meta name="twitter:description" content="{e(ui["desc"], quote=True)}">'
        '<script type="application/ld+json">'
        + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
        + '</script>'
    )
    return out.replace('</head>', head_meta + '</head>')


def build_home_updates_cards(items, lang='en'):
    cta_map = {'en': 'Read update →', 'zh': '阅读动态 →', 'th': 'อ่านรายละเอียด →'}
    cards = []
    for item in items[:3]:
        title, summary, is_translated = _localized_item_copy(item, lang)
        cta_lbl = cta_map[lang] if (is_translated or lang == 'en') else (cta_map[lang] + ' (EN)')
        cards.append(
            f'<article class="insight-card" data-update-id="{e(item["id"], quote=True)}">'
            '<div>'
            f'<div class="insight-meta"><span>{e(localize_category(item["category"], lang))}</span><span>{e(item["date"])}</span></div>'
            f'<h3 class="h3" style="margin-top:6px;">{e(title)}</h3>'
            f'<p class="muted" style="margin-top:6px;font-size:12px;">{e(summary)}</p>'
            '</div>'
            f'<a href="/updates/{e(item["slug"], quote=True)}.html" class="unit-link">{e(cta_lbl)}</a>'
            '</article>'
        )
    return '<div class="grid-3">' + ''.join(cards) + '</div>'


def generate():
    items = load_verified_updates()
    dist = ROOT / 'dist'
    dist_updates = dist / 'updates'
    root_updates = ROOT / 'updates'
    shutil.rmtree(dist_updates, ignore_errors=True)
    dist_updates.mkdir(parents=True, exist_ok=True)
    root_updates.mkdir(parents=True, exist_ok=True)
    valid_names = {f'{item["slug"]}.html' for item in items} | {'index.html'}
    for stale in root_updates.glob('*.html'):
        if stale.name not in valid_names:
            stale.unlink()

    shell_en = _prepare_shell('en')
    for item in items:
        html = render_update_detail(item, items, shell_en)
        (dist_updates / f'{item["slug"]}.html').write_text(html, encoding='utf-8')
        (root_updates / f'{item["slug"]}.html').write_text(html, encoding='utf-8')

    for lang, dist_sub in [
        ('en', dist_updates / 'index.html'),
        ('zh', dist / 'zh' / 'updates' / 'index.html'),
        ('th', dist / 'th' / 'updates' / 'index.html'),
    ]:
        shell = _prepare_shell(lang)
        idx_html = render_updates_index(items, lang, shell)
        dist_sub.parent.mkdir(parents=True, exist_ok=True)
        dist_sub.write_text(idx_html, encoding='utf-8')
        if lang == 'en':
            (root_updates / 'index.html').write_text(idx_html, encoding='utf-8')

    for home_path, lang in [
        (dist / 'index.html', 'en'),
        (dist / 'zh' / 'index.html', 'zh'),
        (dist / 'th' / 'index.html', 'th'),
    ]:
        if home_path.is_file():
            home_html = home_path.read_text(encoding='utf-8')
            if '<!-- latest-updates:start -->' in home_html and '<!-- latest-updates:end -->' in home_html:
                block = '<!-- latest-updates:start -->\n        ' + build_home_updates_cards(items, lang=lang) + '\n        <!-- latest-updates:end -->'
                home_html = re.sub(r'<!-- latest-updates:start -->.*?<!-- latest-updates:end -->', lambda _: block, home_html, flags=re.S)
                home_path.write_text(home_html, encoding='utf-8')

    print(f'PASS: {len(items)} verified published updates compiled to dist/updates/ & homepage #latestUpdates')


if __name__ == '__main__':
    generate()
