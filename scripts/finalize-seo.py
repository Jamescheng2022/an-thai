"""Unified SEO finalizer: builds clean dist/sitemap.xml and validates llms.txt from built dist/ artifacts."""
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'


def collect_content_dates():
    dates = {}
    insights_dir = ROOT / 'content/insights'
    if insights_dir.is_dir():
        for p in insights_dir.glob('*.json'):
            try:
                obj = json.loads(p.read_text(encoding='utf-8'))
                if obj.get('slug') and obj.get('date'):
                    dates[f'insights/{obj["slug"]}.html'] = obj['date']
            except Exception:
                pass
    updates_file = ROOT / 'content/updates.json'
    if updates_file.is_file():
        try:
            obj = json.loads(updates_file.read_text(encoding='utf-8'))
            for item in obj.get('items', []):
                if item.get('status') == 'published' and item.get('verified') is True and item.get('slug') and item.get('date'):
                    dates[f'updates/{item["slug"]}.html'] = item['date']
        except Exception:
            pass
    return dates


def generate():
    dist = ROOT / 'dist'
    assert dist.is_dir(), 'dist/ must exist before running finalize-seo.py'

    vercel_cfg = json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))
    redirect_sources = {r['source'].lstrip('/') for r in vercel_cfg.get('redirects', [])}
    content_dates = collect_content_dates()

    excluded_prefixes = ('_qa/', 'studio/', 'cases/', 'zh/cases/', 'th/cases/', 'assets/', 'content/')
    duplicate_index_files = {'zh/insights.html', 'th/insights.html'}
    urls = []
    for html_file in sorted(dist.rglob('*.html')):
        rel = html_file.relative_to(dist).as_posix()
        if rel.startswith(excluded_prefixes):
            continue
        if rel.endswith('404.html') or rel in redirect_sources or rel in duplicate_index_files:
            continue

        if rel == 'index.html':
            loc = BASE
            prio = '1.0'
        elif rel.endswith('/index.html'):
            loc = BASE + rel[:-len('index.html')]
            prio = '0.8'
        else:
            loc = BASE + rel
            prio = '0.9' if rel in ('testing.html', 'steel-procurement.html') else ('0.7' if rel in ('about.html', 'brochures.html') else '0.8')

        lastmod = content_dates.get(rel)
        urls.append((loc, prio, lastmod))

    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, prio, lastmod in urls:
        lm = f'<lastmod>{escape(lastmod)}</lastmod>' if lastmod else ''
        lines.append(f'  <url><loc>{escape(loc)}</loc>{lm}<priority>{prio}</priority></url>')
    lines.append('</urlset>')
    sitemap_xml = '\n'.join(lines) + '\n'
    ET.fromstring(sitemap_xml)
    (dist / 'sitemap.xml').write_text(sitemap_xml, encoding='utf-8')

    llms_path = dist / 'llms.txt'
    forbidden_markers = [
        'https://an-thai.com/insights.html',
        'https://an-thai.com/services.html',
        'https://an-thai.com/equipment.html',
        'https://an-thai.com/portfolio.html',
        'https://an-thai.com/powder-equipment.html',
        '/cases/',
        '/_qa/',
        '404.html',
        'UPD-202611-',
        'sinoma-hefei-mining',
    ]
    for marker in forbidden_markers:
        assert marker not in sitemap_xml, f'Forbidden marker {marker!r} found in dist/sitemap.xml'
    if llms_path.is_file():
        llms_text = llms_path.read_text(encoding='utf-8')
        for marker in forbidden_markers:
            assert marker not in llms_text, f'Forbidden marker {marker!r} found in dist/llms.txt'

    print(f'PASS: finalize-seo emitted {len(urls)} canonical URLs in dist/sitemap.xml and verified dist/llms.txt.')


if __name__ == '__main__':
    generate()
