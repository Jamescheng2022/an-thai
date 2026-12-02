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
    shutil.copy2(root / 'insights.html', fixture / 'insights.html')
    shutil.copy2(root / 'index.html', fixture / 'index.html')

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

    # 3. Negative gates must reject unverified, future date, missing evidence, banned claim
    neg_cases = [
        ('verified false', {**valid_item, 'verified': False}),
        ('future date', {**valid_item, 'date': '2099-01-01'}),
        ('missing evidence', {**valid_item, 'evidence': 'nonexistent-file-123.md'}),
        ('missing image', {**valid_item, 'image': 'assets/images/missing-999.webp'}),
        ('banned claim', {**valid_item, 'summary': 'We are an accredited laboratory offering lowest price quotes.'}),
    ]
    for label, bad in neg_cases:
        updates_json.write_text(json.dumps({'schemaVersion': '1.0', 'items': [bad]}), encoding='utf-8')
        try:
            module.load_updates(updates_json)
        except AssertionError:
            pass
        else:
            raise AssertionError(f'Negative gate failed to reject: {label}')

print('PASS: updates builder draft exclusion, static rendering, NewsArticle JSON-LD, and negative gates')
