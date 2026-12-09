"""Reconcile dist/sitemap.xml, verify dist/llms.txt, and sync published CTA allowlists in dist/assets/js/site.js."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
BASE = 'https://an-thai.com/'


def is_valid_slug(val):
    return (
        isinstance(val, str)
        and val != 'index'
        and '\\' not in val
        and bool(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', val))
    )


def collect_sitemap_urls():
    vercel_cfg = json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))
    redirect_sources = {r['source'].lstrip('/') for r in vercel_cfg.get('redirects', [])}

    urls = set()
    for p in DIST.rglob('*.html'):
        rel = p.relative_to(DIST).as_posix()
        if rel.startswith('_qa/') or rel.startswith('studio/') or rel == '404.html' or rel.endswith('/404.html'):
            continue
        if rel.startswith('cases/') or rel.startswith('zh/cases/') or rel.startswith('th/cases/'):
            continue
        if rel in redirect_sources:
            continue
        if rel in ('insights.html', 'zh/insights.html', 'th/insights.html'):
            continue  # legacy Discover URLs; canonical is /insights/
        if rel == 'index.html':
            urls.add(BASE)
        elif rel.endswith('/index.html'):
            urls.add(BASE + rel[:-len('index.html')])
        else:
            urls.add(BASE + rel)
    return sorted(urls)


def verify_and_update_llms(published_articles, published_updates, published_brochures):
    llms_path = DIST / 'llms.txt'
    assert llms_path.is_file(), 'dist/llms.txt is mandatory and missing'
    text = llms_path.read_text(encoding='utf-8')
    assert '/data-centers.html' in text, 'dist/llms.txt must reference /data-centers.html'
    assert '/insights/' in text, 'dist/llms.txt must reference /insights/'
    assert '/updates/' in text, 'dist/llms.txt must reference /updates/'

    additions = []
    if '## Verified Updates' not in text:
        additions.append('\n## Verified Updates\n')
        additions.append(f'- {BASE}updates/')
        for u in published_updates:
            additions.append(f'- [{u["title"]}]({BASE}updates/{u["slug"]}.html)')

    if '## Technical Brochures' not in text:
        additions.append('\n## Technical Brochures\n')
        for b in published_brochures:
            additions.append(f'- [{b["title"]}]({BASE}brochures.html?doc={b["id"]})')

    if additions:
        text = text.rstrip() + '\n' + '\n'.join(additions) + '\n'
        llms_path.write_text(text, encoding='utf-8')


def sync_site_js_allowlists(published_articles, published_updates, published_brochures):
    site_js_path = DIST / 'assets' / 'js' / 'site.js'
    assert site_js_path.is_file(), 'Missing dist/assets/js/site.js'
    js_text = site_js_path.read_text(encoding='utf-8')

    article_slugs = sorted({a['slug'] for a in published_articles if is_valid_slug(a.get('slug'))})
    update_slugs = sorted({u['slug'] for u in published_updates if is_valid_slug(u.get('slug'))})
    brochure_ids = sorted({b['id'] for b in published_brochures if is_valid_slug(b.get('id'))})

    allowlist = {
        'article': article_slugs,
        'update': update_slugs,
        'brochure': brochure_ids,
    }
    marker_start = '/*__PUBLISHED_SLUGS_START__*/'
    marker_end = '/*__PUBLISHED_SLUGS_END__*/'
    assert marker_start in js_text and marker_end in js_text, 'Missing PUBLISHED_SLUGS sync markers in site.js'

    replacement = f'{marker_start}{json.dumps(allowlist, separators=(",", ":"))}{marker_end}'
    updated_js = re.sub(
        re.escape(marker_start) + r'.*?' + re.escape(marker_end),
        lambda _: replacement,
        js_text,
        count=1,
        flags=re.S,
    )
    site_js_path.write_text(updated_js, encoding='utf-8')
    return allowlist


def sync_discover_alias_canonicals():
    """Point built .html Discover aliases cleanly at canonical /insights/ routes."""
    for rel, canon in (
        ('insights.html', f'{BASE}insights/'),
        ('zh/insights.html', f'{BASE}zh/insights/'),
        ('th/insights.html', f'{BASE}th/insights/'),
    ):
        alias_path = DIST / rel
        if alias_path.is_file():
            text = alias_path.read_text(encoding='utf-8')
            text = re.sub(
                r'<link\s+rel="canonical"\s+href="[^"]*"\s*/?>',
                f'<link rel="canonical" href="{canon}" />',
                text,
                count=1,
            )
            text = re.sub(
                r'<meta\s+property="og:url"\s+content="[^"]*"\s*/?>',
                f'<meta property="og:url" content="{canon}" />',
                text,
                count=1,
            )
            alias_path.write_text(text, encoding='utf-8')


def main():
    assert DIST.is_dir(), 'dist/ directory missing; run build-static.cjs first'
    sync_discover_alias_canonicals()
    urls = collect_sitemap_urls()
    urlset_body = ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{urlset_body}'
        '</urlset>\n'
    )
    (DIST / 'sitemap.xml').write_text(sitemap_xml, encoding='utf-8')
    ET.fromstring(sitemap_xml)

    published_articles = [
        json.loads(p.read_text(encoding='utf-8'))
        for p in sorted((ROOT / 'content' / 'insights').glob('*.json'))
    ]
    raw_updates = json.loads((ROOT / 'content' / 'updates.json').read_text(encoding='utf-8'))
    published_updates = [
        u for u in raw_updates.get('items', [])
        if u.get('status') == 'published' and u.get('verified') is True
    ]
    raw_brochures = json.loads((ROOT / 'assets' / 'data' / 'brochures.json').read_text(encoding='utf-8'))
    published_brochures = [
        b for b in raw_brochures.get('brochures', [])
        if b and b.get('published') is True
    ]

    verify_and_update_llms(published_articles, published_updates, published_brochures)
    allowlist = sync_site_js_allowlists(published_articles, published_updates, published_brochures)
    print(
        f'PASS: finalize-seo synced {len(urls)} sitemap URLs, verified dist/llms.txt, '
        f'and injected allowlist (articles={len(allowlist["article"])}, updates={len(allowlist["update"])}, brochures={len(allowlist["brochure"])})'
    )


if __name__ == '__main__':
    main()
