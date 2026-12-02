"""Render verified public Updates from content/updates.json into static, SEO-indexable pages."""
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'
e = escape

TYPE_LABELS = {
    'article-release': 'Article Release',
    'brochure-release': 'Brochure Release',
    'technical-digest': 'Technical Digest',
    'standards-note': 'Standards Note',
    'capability-note': 'Capability Note',
}

DEFAULT_OPS = {
    'allowedUpdateTypes': list(TYPE_LABELS.keys()),
    'units': {
        'testing': {'ctaRoute': 'engineering', 'labels': {'en': '01 Testing & Engineering', 'zh': '01 检测与工程', 'th': '01 ทดสอบและวิศวกรรม'}},
        'steel': {'ctaRoute': 'steel', 'labels': {'en': '02 Steel Structures', 'zh': '02 钢结构', 'th': '02 โครงสร้างเหล็ก'}},
        'powder': {'ctaRoute': 'powder', 'labels': {'en': '03 Cement & Mining', 'zh': '03 水泥与矿山', 'th': '03 ปูนซีเมนต์และเหมือง'}},
        'instruments': {'ctaRoute': 'instruments', 'labels': {'en': '04 Testing Equipment', 'zh': '04 检测设备', 'th': '04 เครื่องมือทดสอบ'}},
    },
    'unitRouteAliases': {
        'engineering': 'testing',
        'testing': 'testing',
        'steel': 'steel',
        'powder': 'powder',
        'cement-mining': 'powder',
        'instruments': 'instruments',
        'company': 'testing',
    },
    'bannedClaimPatterns': [
        'accredited laboratory',
        'authorized distributor',
        'sole distributor',
        'exclusive distributor',
        'completed project for',
        'guaranteed approval',
        'lowest price',
        'placeholder@',
        r'example\.com',
        'sourcerating',
        'live chat',
    ],
}


def load_ops():
    p = ROOT / 'config/site-ops.json'
    if p.is_file():
        try:
            data = json.loads(p.read_text(encoding='utf-8'))
            merged = dict(DEFAULT_OPS)
            merged.update(data)
            return merged
        except Exception:
            return DEFAULT_OPS
    return DEFAULT_OPS


def valid_link_href(raw):
    if not isinstance(raw, str) or not raw.strip():
        return False
    val = raw.strip()
    if '\\' in val or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in val):
        return False
    if val.startswith('https://'):
        try:
            part = urlsplit(val)
            return bool(part.hostname) and not part.username and not part.password
        except ValueError:
            return False
    if val.startswith('/') and not val.startswith('//'):
        path_only = val.split('#', 1)[0].split('?', 1)[0]
        return '..' not in Path(path_only.lstrip('/')).parts
    return False


def valid_evidence(raw):
    if not isinstance(raw, str) or not raw.strip():
        return False
    val = raw.strip()
    if val.startswith('https://'):
        try:
            part = urlsplit(val)
            return bool(part.hostname) and not any(c.isspace() for c in val)
        except ValueError:
            return False
    rel = val.lstrip('/')
    if '..' in Path(rel).parts:
        return False
    return (ROOT / rel).exists()


def resolve_unit(raw_unit, ops):
    aliases = ops.get('unitRouteAliases', DEFAULT_OPS['unitRouteAliases'])
    key = aliases.get(str(raw_unit or '').strip().lower(), str(raw_unit or '').strip().lower())
    units = ops.get('units', DEFAULT_OPS['units'])
    if key not in units:
        raise AssertionError(f'Unknown update unit: {raw_unit!r}')
    return key


def check_banned_claims(text, ops, item_id):
    patterns = ops.get('bannedClaimPatterns', DEFAULT_OPS['bannedClaimPatterns'])
    for pat in patterns:
        if re.search(pat, text, re.I):
            raise AssertionError(f'Banned claim pattern {pat!r} detected in update {item_id}')


def load_updates(json_path=None, today_iso=None):
    ops = load_ops()
    p = json_path or (ROOT / 'content/updates.json')
    if not p.is_file():
        return []
    payload = json.loads(p.read_text(encoding='utf-8'))
    raw_items = payload.get('items', [])
    today_str = today_iso or date.today().isoformat()
    allowed_types = set(ops.get('allowedUpdateTypes', DEFAULT_OPS['allowedUpdateTypes']))

    published = []
    seen_slugs = set()
    seen_titles = set()
    for item in raw_items:
        status = item.get('status', 'draft')
        if status == 'draft':
            continue
        assert status == 'published', (item.get('id'), f'Unexpected status {status!r}')
        assert item.get('verified') is True, (item.get('id'), 'Published update must have verified === true')

        slug = item.get('slug', '')
        assert isinstance(slug, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug), (item.get('id'), 'Invalid slug')
        assert slug != 'index', (item.get('id'), 'Reserved update slug index')
        assert slug not in seen_slugs, (slug, 'Duplicate update slug')
        seen_slugs.add(slug)

        title = item.get('title', '')
        assert isinstance(title, str) and title.strip(), (slug, 'Missing title')
        title_norm = title.strip().lower()
        assert title_norm not in seen_titles, (slug, 'Duplicate update title')
        seen_titles.add(title_norm)

        item_date = item.get('date', '')
        date.fromisoformat(item_date)
        assert item_date <= today_str, (slug, f'Future date {item_date} > {today_str} not allowed')

        u_type = item.get('type', '')
        assert u_type in allowed_types, (slug, f'Disallowed update type {u_type!r}')

        unit_key = resolve_unit(item.get('unit'), ops)

        summary = item.get('summary', '')
        assert isinstance(summary, str) and 10 <= len(summary.strip()) <= 240, (slug, 'Invalid summary length')

        body = item.get('body', [])
        assert isinstance(body, list) and len(body) >= 1 and all(isinstance(x, str) and x.strip() for x in body), (slug, 'Body must be non-empty list of strings')

        img = str(item.get('image', '')).strip().lstrip('/')
        assert img.startswith('assets/') and '..' not in Path(img).parts, (slug, 'Invalid image path')
        assert (ROOT / img).is_file(), (slug, f'Missing image file {img}')
        assert type(item.get('image_width')) is int and item['image_width'] > 0, (slug, 'Invalid image_width')
        assert type(item.get('image_height')) is int and item['image_height'] > 0, (slug, 'Invalid image_height')
        assert isinstance(item.get('image_alt'), str) and item['image_alt'].strip(), (slug, 'Missing image_alt')
        assert isinstance(item.get('image_provenance'), str) and item['image_provenance'].strip(), (slug, 'Missing image_provenance')

        evidence = item.get('evidence', '')
        assert valid_evidence(evidence), (slug, f'Evidence path/URL does not resolve: {evidence!r}')

        for href_field in ('ref_href', 'cta_href'):
            if href_field in item and item[href_field] is not None:
                assert valid_link_href(item[href_field]), (slug, f'Unsafe {href_field}: {item[href_field]!r}')

        full_text = ' '.join([title, summary, item['image_alt'], item['image_provenance']] + body)
        check_banned_claims(full_text, ops, slug)

        norm = dict(item)
        norm['slug'] = slug
        norm['unit_key'] = unit_key
        norm['image'] = img
        published.append(norm)

    return sorted(published, key=lambda x: (x['date'], x['slug']), reverse=True)


def render_update_page(item, items, shell, ops):
    url = BASE + 'updates/' + item['slug'] + '.html'
    image_url = BASE + item['image']
    unit_cfg = ops['units'][item['unit_key']]
    unit_label = unit_cfg['labels']['en']
    type_label = TYPE_LABELS.get(item['type'], 'Engineering Update')

    graph = [
        {
            '@type': 'NewsArticle',
            'headline': item['title'],
            'description': item['summary'],
            'image': image_url,
            'datePublished': item['date'],
            'author': {'@type': 'Organization', 'name': 'AN-THAI Engineering'},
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

    body_html = ''.join(f'<p>{e(p)}</p>' for p in item['body'])
    ref_href = item.get('ref_href') or unit_cfg.get('page', '/contact.html')
    ref_label = item.get('ref_label') or 'Explore Related Engineering Resource'
    evidence_html = (
        '<ul class="insight-source-links">'
        f'<li><a href="{e(ref_href, quote=True)}">{e(ref_label)}</a></li>'
        '</ul>'
    )

    related = [x for x in items if x['slug'] != item['slug']][:3]
    if related:
        related_html = '<ul class="insight-related-list">' + ''.join(
            f'<li><a href="/updates/{e(x["slug"], quote=True)}.html"><span>{e(x["title"])}</span><span class="arrow" aria-hidden="true">→</span></a></li>'
            for x in related
        ) + '</ul>'
    else:
        related_html = '<p><a class="arrow-link" href="/updates/">Browse all Updates <span>→</span></a></p>'

    cta_route = unit_cfg.get('ctaRoute', 'engineering')
    cta_href = item.get('cta_href') or f'/contact.html?type={cta_route}#enquiry-form'
    cta_label = item.get('cta_label') or 'Discuss This Scope With AN-THAI'
    cta_note = item.get('cta_note') or 'Share your project location, specifications, and schedule for engineering coordination.'

    values = {
        'title': e(item['title']),
        'unit_label': e(unit_label),
        'type_label': e(type_label),
        'date': e(item['date']),
        'image': e('/' + item['image']),
        'width': str(item['image_width']),
        'height': str(item['image_height']),
        'image_alt': e(item['image_alt']),
        'image_provenance': e(item['image_provenance']),
        'body_html': body_html,
        'evidence_html': evidence_html,
        'related': related_html,
        'cta_href': e(cta_href, quote=True),
        'cta_target_key': e(cta_route, quote=True),
        'cta_label': e(cta_label),
        'cta_note': e(cta_note),
        'slug': e(item['slug'], quote=True),
        'unit': e(item['unit_key'], quote=True),
    }

    body_tpl = (ROOT / 'templates/update.html').read_text(encoding='utf-8')
    for k, v in values.items():
        body_tpl = body_tpl.replace('{{' + k + '}}', v)

    out = re.sub(r'<main.*?</main>', lambda _: body_tpl, shell, flags=re.S)
    out = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(item["title"])} | AN-THAI Updates</title>', out)
    out = re.sub(r'<link rel="alternate"[^>]*>', '', out)
    out = re.sub(r'<nav class="language-switch".*?</nav>', '', out, flags=re.S)
    update_lang_nav = (
        '<nav class="lang-switch" aria-label="Language">'
        f'<a href="/updates/{e(item["slug"], quote=True)}.html" class="lang-btn" data-language="en" data-lang="EN" lang="en" hreflang="en" aria-current="true" aria-pressed="true">EN</a>'
        '<a href="/zh/index.html" class="lang-btn" data-language="zh" data-lang="ZH" lang="zh-CN" hreflang="zh-CN" aria-pressed="false">中文</a>'
        '<a href="/th/index.html" class="lang-btn" data-language="th" data-lang="TH" lang="th" hreflang="th" aria-pressed="false">ไทย</a>'
        '</nav>'
    )
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: update_lang_nav, out, flags=re.S)
    out = re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>', '', out)
    out = re.sub(r'<link rel="canonical"[^>]*>', '', out)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)

    head = f'<link rel="canonical" href="{url}"><meta name="description" content="{e(item["summary"][:160], quote=True)}">'
    for attr, key, val in [
        ('property', 'og:site_name', 'AN-THAI Engineering'),
        ('property', 'og:locale', 'en_TH'),
        ('property', 'og:type', 'article'),
        ('property', 'og:title', item['title']),
        ('property', 'og:description', item['summary'][:160]),
        ('property', 'og:url', url),
        ('property', 'og:image', image_url),
        ('property', 'og:image:alt', item['image_alt']),
        ('name', 'twitter:card', 'summary_large_image'),
        ('name', 'twitter:title', item['title']),
        ('name', 'twitter:description', item['summary'][:160]),
        ('name', 'twitter:image', image_url),
        ('name', 'twitter:image:alt', item['image_alt']),
    ]:
        head += f'<meta {attr}="{key}" content="{e(val, quote=True)}">'
    head += '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
    return out.replace('</head>', head + '</head>')


def render_updates_index(items, shell, ops):
    url = BASE + 'updates/'
    if items:
        cards = []
        for item in items:
            unit_label = ops['units'][item['unit_key']]['labels']['en']
            cards.append(
                f'<article class="insight-card" data-article-units="{e(item["unit_key"], quote=True)}">'
                f'<a class="insight-card__media" href="/updates/{e(item["slug"], quote=True)}.html" tabindex="-1" aria-hidden="true">'
                f'<img src="/{e(item["image"], quote=True)}" alt="{e(item["image_alt"], quote=True)}" width="{item["image_width"]}" height="{item["image_height"]}" loading="lazy" decoding="async">'
                '</a>'
                '<div class="insight-card__body">'
                '<div class="insight-card__meta">'
                f'<time datetime="{e(item["date"])}">{e(item["date"])}</time>'
                '<span class="insight-card__sep" aria-hidden="true">·</span>'
                f'<span class="insight-card__author">{e(unit_label)}</span>'
                '</div>'
                f'<h2 class="insight-card__title"><a href="/updates/{e(item["slug"], quote=True)}.html">{e(item["title"])}</a></h2>'
                f'<p class="insight-card__desc">{e(item["summary"])}</p>'
                f'<a class="insight-card__cta" href="/updates/{e(item["slug"], quote=True)}.html">Read update <span aria-hidden="true">→</span></a>'
                '</div>'
                '</article>'
            )
        grid_html = '<div class="insights-grid">' + ''.join(cards) + '</div>'
    else:
        grid_html = '<div class="insights-empty-wrap"><p class="insights-empty">Verified engineering updates will appear here once published.</p></div>'

    main_html = (
        '<main id="main-content">'
        '<section class="section">'
        '<div class="container" style="display:flex;flex-direction:column;gap:20px;">'
        '<div>'
        '<h1 class="h2" style="font-size:clamp(26px,4vw,38px);">Engineering Updates</h1>'
        '<p class="muted" style="margin-top:6px;max-width:760px;">Verified technical digests, standards notes, brochure releases, and resource updates across AN-THAI\'s four business lines.</p>'
        '</div>'
        + grid_html +
        '</div>'
        '</section>'
        '</main>'
    )
    out = re.sub(r'<main.*?</main>', lambda _: main_html, shell, flags=re.S)
    out = re.sub(r'<title>.*?</title>', '<title>Engineering Updates | AN-THAI Engineering</title>', out)
    out = re.sub(r'<link rel="alternate"[^>]*>', '', out)
    out = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}" />', out)
    desc = 'Verified engineering digests, standards notes, brochure releases, and technical updates from AN-THAI Engineering.'
    out = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{e(desc, quote=True)}" />', out)
    out = re.sub(r'<meta property="og:title"[^>]*>', '<meta property="og:title" content="Engineering Updates | AN-THAI Engineering" />', out)
    out = re.sub(r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{e(desc, quote=True)}" />', out)
    out = re.sub(r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{url}" />', out)
    lang_nav = (
        '<nav class="lang-switch" aria-label="Language">'
        '<a href="/updates/index.html" class="lang-btn" data-language="en" data-lang="EN" lang="en" hreflang="en" aria-current="true" aria-pressed="true">EN</a>'
        '<a href="/zh/index.html" class="lang-btn" data-language="zh" data-lang="ZH" lang="zh-CN" hreflang="zh-CN" aria-pressed="false">中文</a>'
        '<a href="/th/index.html" class="lang-btn" data-language="th" data-lang="TH" lang="th" hreflang="th" aria-pressed="false">ไทย</a>'
        '</nav>'
    )
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: lang_nav, out, flags=re.S)
    return out


def build_home_updates_section(items, lang, ops):
    if not items:
        return ''
    heading = {'en': 'Latest Updates', 'zh': '企业动态（英文原稿）', 'th': 'อัปเดตล่าสุด (ต้นฉบับ EN)'}.get(lang, 'Latest Updates')
    all_label = {'en': 'All Updates →', 'zh': '全部动态 →', 'th': 'ดูอัปเดตทั้งหมด →'}.get(lang, 'All Updates →')
    read_label = {'en': 'Read Update →', 'zh': '阅读动态（英文原稿）→', 'th': 'อ่านอัปเดต (ต้นฉบับ EN) →'}.get(lang, 'Read Update →')

    cards = []
    for item in items[:3]:
        unit_label = ops['units'][item['unit_key']]['labels'].get(lang, ops['units'][item['unit_key']]['labels']['en'])
        # Keep EN/TH free of CJK leakage unless clean localized text is supplied; default safely to EN
        title_text = item.get('title_zh', item['title']) if lang == 'zh' else (item.get('title_th', item['title']) if lang == 'th' else item['title'])
        summary_text = item.get('summary_zh', item['summary']) if lang == 'zh' else (item.get('summary_th', item['summary']) if lang == 'th' else item['summary'])
        cards.append(
            f'<article class="insight-card" data-update-unit="{e(item["unit_key"], quote=True)}">'
            '<div>'
            f'<div class="insight-meta"><span>{e(unit_label)}</span><span>{e(item["date"])}</span></div>'
            f'<h3 class="h3" style="margin-top:6px;">{e(title_text)}</h3>'
            f'<p class="muted" style="margin-top:6px;font-size:12px;">{e(summary_text)}</p>'
            '</div>'
            f'<a href="/updates/{e(item["slug"], quote=True)}.html" class="unit-link">{e(read_label)}</a>'
            '</article>'
        )

    return (
        '<section id="latestUpdates" class="section">'
        '<div class="container">'
        '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">'
        f'<h2 class="h2">{e(heading)}</h2>'
        f'<a href="/updates/" class="unit-link">{e(all_label)}</a>'
        '</div>'
        '<div class="grid-3">' + ''.join(cards) + '</div>'
        '</div>'
        '</section>'
    )


def generate():
    ops = load_ops()
    items = load_updates()
    dist = ROOT / 'dist'
    shell = (dist / 'insights.html').read_text(encoding='utf-8') if (dist / 'insights.html').is_file() else (ROOT / 'insights.html').read_text(encoding='utf-8')

    for base_dir in (dist / 'updates', ROOT / 'updates'):
        base_dir.mkdir(parents=True, exist_ok=True)
        for old_html in base_dir.glob('*.html'):
            old_html.unlink()

    index_html = render_updates_index(items, shell, ops)
    (dist / 'updates/index.html').write_text(index_html, encoding='utf-8')
    (ROOT / 'updates/index.html').write_text(index_html, encoding='utf-8')

    for item in items:
        page_html = render_update_page(item, items, shell, ops)
        (dist / 'updates' / f'{item["slug"]}.html').write_text(page_html, encoding='utf-8')
        (ROOT / 'updates' / f'{item["slug"]}.html').write_text(page_html, encoding='utf-8')

    for home_path, lang in [(dist / 'index.html', 'en'), (dist / 'zh/index.html', 'zh'), (dist / 'th/index.html', 'th')]:
        if home_path.is_file():
            home_html = home_path.read_text(encoding='utf-8')
            if '<!-- latest-updates:start -->' in home_html:
                section_html = build_home_updates_section(items, lang, ops)
                replacement = f'<!-- latest-updates:start -->\n    {section_html}\n    <!-- latest-updates:end -->' if section_html else '<!-- latest-updates:start --><!-- latest-updates:end -->'
                home_html = re.sub(r'<!-- latest-updates:start -->.*?<!-- latest-updates:end -->', lambda _: replacement, home_html, flags=re.S)
                home_path.write_text(home_html, encoding='utf-8')

    llms_path = dist / 'llms.txt'
    if llms_path.is_file():
        llms = llms_path.read_text(encoding='utf-8')
        if '## Updates' not in llms:
            llms += '\n## Updates\n\n- ' + BASE + 'updates/\n'
            for item in items:
                llms += f'- [{item["title"]}]({BASE}updates/{item["slug"]}.html)\n'
            llms_path.write_text(llms, encoding='utf-8')

    print(f'PASS: {len(items)} verified updates built (drafts strictly excluded).')


if __name__ == '__main__':
    generate()
