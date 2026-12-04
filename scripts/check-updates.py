"""Verify built verified Updates pages, draft exclusion, evidence links, and homepage SSR cards."""
from pathlib import Path
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET

_spec = importlib.util.spec_from_file_location('build_updates_mod', Path(__file__).resolve().parent / 'build-updates.py')
_build_updates = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_build_updates)
load_verified_updates = _build_updates.load_verified_updates
resolve_evidence_url = _build_updates.resolve_evidence_url
load_published_brochure_ids = _build_updates.load_published_brochure_ids

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'


def main():
    raw_updates = json.loads((ROOT / 'content' / 'updates.json').read_text(encoding='utf-8'))
    draft_items = [x for x in raw_updates.get('items', []) if x.get('status') != 'published' or x.get('verified') is not True]

    # Ensure build-updates module import works even with hyphenated filename
    assert not (DIST / 'content').exists(), 'Authoring content/ directory must not exist in dist/'
    assert not (DIST / 'content' / 'updates.json').exists(), 'Raw updates.json must never be copied to dist/'

    published_brochures = load_published_brochure_ids()
    # Validate directly
    published = load_verified_updates()
    assert len(published) >= 1, 'Expected at least 1 verified published update'

    # Strict parity check: emitted detail files must match ONLY verified published slugs
    emitted_slugs = {p.stem for p in (DIST / 'updates').glob('*.html') if p.stem != 'index'}
    expected_slugs = {item['slug'] for item in published}
    assert emitted_slugs == expected_slugs, f'Updates detail mismatch: emitted={sorted(emitted_slugs)} expected={sorted(expected_slugs)}'

    # Negative security/validation gates
    for bad_ev in [
        '//attacker.example/phish',
        '/content/updates.json',
        '/docs/owner/ANTHAI_COMPANY_CREDENTIALS.md',
        '/updates/%2e%2e/content/updates.json',
        '/insights\\..\\about.html',
        '/assets/downloads/an-thai-engineering-profile-th-en-2026.pdf',
    ]:
        try:
            resolve_evidence_url(bad_ev, published_brochures)
        except AssertionError:
            pass
        else:
            raise AssertionError(f'Accepted unsafe evidence path: {bad_ev}')

    xss_sample = dict(published[0], category='Cat<script>alert(1)</script>')
    xss_html = _build_updates.render_update_detail(xss_sample, [xss_sample], (DIST / 'insights.html').read_text(encoding='utf-8'))
    assert 'Cat&lt;script&gt;alert(1)&lt;/script&gt;' in xss_html and 'Cat<script>alert(1)</script>' not in xss_html, 'Update category must be HTML escaped'

    for item in published:
        for ev in item['evidence']:
            resolve_evidence_url(ev['url'], published_brochures)
        page = DIST / 'updates' / f'{item["slug"]}.html'
        assert page.is_file(), f'Missing compiled update page: {page}'
        html = page.read_text(encoding='utf-8')
        assert f'<h1>{item["title"]}</h1>' not in html and '<h1 class="insight-title">' in html, f'Missing h1 in {page}'
        assert re.search(r'<meta name="description" content="[^"]{1,160}"', html), f'Invalid meta description in {page}'

    for lang_sub in [DIST / 'updates' / 'index.html', DIST / 'zh' / 'updates' / 'index.html', DIST / 'th' / 'updates' / 'index.html']:
        assert lang_sub.is_file(), f'Missing updates index page: {lang_sub}'

    for home_sub in [DIST / 'index.html', DIST / 'zh' / 'index.html', DIST / 'th' / 'index.html']:
        home_html = home_sub.read_text(encoding='utf-8')
        assert 'id="latestUpdates"' in home_html, f'Missing #latestUpdates container on {home_sub}'
        assert 'data-update-id=' in home_html, f'Homepage #latestUpdates missing SSR cards on {home_sub}'

    # Verify zero draft IDs or draft audit notes leak into dist HTML/XML/JS
    draft_tokens = [d['id'] for d in draft_items] + ['audit_note', 'pending source verification']
    for artifact in list(DIST.rglob('*.html')) + [DIST / 'sitemap.xml', DIST / 'llms.txt']:
        if not artifact.is_file():
            continue
        txt = artifact.read_text(encoding='utf-8', errors='ignore')
        for tok in draft_tokens:
            assert tok not in txt, f'Draft token {tok!r} leaked into {artifact}'

    sitemap_locs = {x.text for x in ET.parse(DIST / 'sitemap.xml').iter() if x.tag.endswith('}loc')}
    assert 'https://an-thai.com/updates/' in sitemap_locs, 'dist/sitemap.xml missing /updates/'
    for item in published:
        assert f'https://an-thai.com/updates/{item["slug"]}.html' in sitemap_locs, f'Missing update URL in sitemap: {item["slug"]}'

    print(f'PASS: {len(published)} verified updates checked; {len(draft_items)} drafts strictly isolated from dist/')


if __name__ == '__main__':
    main()
