"""Test suite for scripts/build-updates.py gates, draft exclusion, and static SEO output."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile

root = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('updates', root / 'scripts/build-updates.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

with tempfile.TemporaryDirectory(prefix='.updates-check-', dir=root) as tmp:
    fixture = Path(tmp)
    for d in ('dist', 'templates', 'assets', 'config'):
        shutil.copytree(root / d, fixture / d)
    (fixture / 'content').mkdir(parents=True, exist_ok=True)
    for root_html in root.glob('*.html'):
        shutil.copy2(root_html, fixture / root_html.name)

    # 1. Drafts-only file produces 0 updates and zero #latestUpdates on homepage
    draft_only = {
        'schemaVersion': '1.0',
        'items': [{
            'id': 'UPD-DRAFT-1',
            'status': 'draft',
            'verified': False,
            'date': '2026-11-20',
            'title': 'Internal Draft Calibration',
            'summary': 'Should stay hidden.',
        }],
    }
    updates_json = fixture / 'content/updates.json'
    updates_json.write_text(json.dumps(draft_only), encoding='utf-8')
    module.ROOT = fixture
    module.generate()
    assert 'latestUpdates' not in (fixture / 'dist/index.html').read_text(encoding='utf-8')
    assert not (fixture / 'dist/updates/UPD-DRAFT-1.html').exists()

    # 2. Valid published update builds standalone page, index card, and homepage #latestUpdates
    valid_item = {
        'id': 'UPD-TEST-01',
        'slug': 'test-verified-steel-digest',
        'status': 'published',
        'verified': True,
        'date': '2026-12-02',
        'type': 'technical-digest',
        'unit': 'steel',
        'title': 'Structural Steel Mill Certificate Verification Checklist',
        'summary': 'Concise checklist for heat-number traceability and EN 10204 3.1 mill certificate verification.',
        'body': ['Inspect heat numbers before loading.', 'Verify ultrasonic test reports at hold points.'],
        'image': 'assets/images/steel/steel-welding.webp',
        'image_width': 900,
        'image_height': 506,
        'image_alt': 'Welding inspection in a steel fabrication workshop',
        'image_provenance': 'Editorial industry photography (Unsplash License, Cemrecan Yurtman); illustrative.',
        'evidence': 'steel-procurement.html',
        'ref_href': '/steel-procurement.html',
        'ref_label': 'Steel Structures & Procurement',
    }
    updates_json.write_text(json.dumps({'schemaVersion': '1.0', 'items': [draft_only['items'][0], valid_item]}), encoding='utf-8')
    module.generate()
    assert 'id="latestUpdates"' in (fixture / 'dist/index.html').read_text(encoding='utf-8')
    item_html = (fixture / 'dist/updates/test-verified-steel-digest.html').read_text(encoding='utf-8')
    assert 'NewsArticle' in item_html and 'BreadcrumbList' in item_html and 'data-track="content_cta_click"' in item_html

    # 3. Negative gates must reject unverified, future date, missing evidence, banned claim, unsafe links
    neg_cases = [
        ('verified false', {**valid_item, 'verified': False}, 'Published update must have verified === true'),
        ('future date', {**valid_item, 'date': '2099-01-01'}, 'Future date'),
        ('missing evidence', {**valid_item, 'evidence': 'nonexistent-file-123.md'}, 'Evidence path/URL does not resolve'),
        ('missing image', {**valid_item, 'image': 'assets/images/missing-999.webp'}, 'Missing image file'),
        ('banned claim', {**valid_item, 'summary': 'We are an accredited laboratory offering lowest price quotes.'}, 'Banned claim pattern'),
        ('unsafe ref_href', {**valid_item, 'ref_href': 'javascript:alert(1)'}, 'Unsafe ref_href'),
        ('backslash ref_href', {**valid_item, 'ref_href': '/\\evil.example'}, 'Unsafe ref_href'),
        ('unsafe cta_href', {**valid_item, 'cta_href': 'http://evil.example/'}, 'Unsafe cta_href'),
        ('reserved slug index', {**valid_item, 'slug': 'index'}, 'Reserved update slug index'),
    ]
    for label, bad, expected_err in neg_cases:
        updates_json.write_text(json.dumps({'schemaVersion': '1.0', 'items': [bad]}), encoding='utf-8')
        try:
            module.load_updates(updates_json)
        except AssertionError as err:
            assert expected_err in str(err), f'{label} raised unexpected message: {err}'
        else:
            raise AssertionError(f'Negative gate failed to reject: {label}')

# 4. Verify live dist tree never leaks content/updates.json or draft items/notes
assert not (root / 'dist/content').exists(), 'dist/content authoring JSONs must be excluded from public artifact'
assert not (root / 'dist/content/updates.json').exists(), 'dist/content/updates.json must be excluded from public artifact'
for dist_file in (root / 'dist').rglob('*'):
    if dist_file.is_file() and dist_file.suffix.lower() in {'.html', '.json', '.xml', '.txt'}:
        txt = dist_file.read_text(encoding='utf-8', errors='ignore')
        assert 'UPD-202611-' not in txt, f'Draft update ID leaked into {dist_file}'
        assert '"audit_note"' not in txt and 'audit_note' not in txt, f'Draft audit_note leaked into {dist_file}'

# 5. Verify finalize-seo fails closed if dist/llms.txt is missing
seo_spec = importlib.util.spec_from_file_location('finalize_seo', root / 'scripts/finalize-seo.py')
seo_mod = importlib.util.module_from_spec(seo_spec)
seo_spec.loader.exec_module(seo_mod)
with tempfile.TemporaryDirectory(prefix='.seo-check-', dir=root) as seo_tmp:
    seo_fix = Path(seo_tmp)
    for d in ('dist', 'assets', 'config'):
        shutil.copytree(root / d, seo_fix / d)
    shutil.copy2(root / 'vercel.json', seo_fix / 'vercel.json')
    (seo_fix / 'dist/llms.txt').unlink()
    seo_mod.ROOT = seo_fix
    try:
        seo_mod.generate()
    except AssertionError as err:
        assert 'llms.txt' in str(err), f'Unexpected finalize-seo error: {err}'
    else:
        raise AssertionError('finalize-seo passed silently when dist/llms.txt was missing')

    # Verify finalize-seo requires explicit published === true on brochures allowlist
    (seo_fix / 'dist/llms.txt').write_text((root / 'dist/llms.txt').read_text(encoding='utf-8'), encoding='utf-8')
    shutil.copytree(root / 'content', seo_fix / 'content')
    b_cfg = json.loads((seo_fix / 'assets/data/brochures.json').read_text(encoding='utf-8'))
    b_cfg['brochures'].append({'id': 'implicit-unpublished-brochure', 'published': None})
    b_cfg['brochures'].append({'id': 'omitted-published-brochure'})
    (seo_fix / 'assets/data/brochures.json').write_text(json.dumps(b_cfg), encoding='utf-8')
    seo_mod.generate()
    site_js_out = (seo_fix / 'dist/assets/js/site.js').read_text(encoding='utf-8')
    assert 'implicit-unpublished-brochure' not in site_js_out
    assert 'omitted-published-brochure' not in site_js_out
    assert 'anthai-testing-engineering-cn-en' in site_js_out

print('PASS: updates builder draft exclusion, static rendering, NewsArticle JSON-LD, and negative gates')
