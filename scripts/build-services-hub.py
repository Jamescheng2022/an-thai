"""Generate the Services hub (/services/, /zh/services/, /th/services/) into dist/.

The hub provides a clear map of AN-THAI's five business categories and their
concrete capabilities. Chips deep-link to `#cap-N` anchors on each enriched
service page. The legacy /services.html 301 redirect stays untouched.
"""
from html import escape as e
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'

ICONS = {
    'testing': '<path d="M12 3v13M7 16h10M5 21h14M9 7h6"/>',
    'steel': '<path d="M4 4h16v16H4zM4 4l16 16M20 4L4 20"/>',
    'cement': '<path d="M3 20V9l5 3V9l5 3V5h4v15zM3 20h18"/>',
    'instruments': '<path d="M4 17a8 8 0 1116 0M12 17l4-5"/>',
    'data': '<rect x="5" y="3" width="14" height="18"/><path d="M8 8h8M8 12h8M8 16h4"/>',
}

CATS = [
    ('testing', 'testing.html', [
        (1, {'en': 'Static load (SLT)', 'zh': '静载试验 SLT', 'th': 'ทดสอบแบกทานสถิต SLT'}),
        (2, {'en': 'Dynamic (PDA)', 'zh': '高应变 PDA', 'th': 'ไดนามิก PDA'}),
        (3, {'en': 'Integrity (PIT)', 'zh': '低应变 PIT', 'th': 'ความสมบูรณ์ PIT'}),
        (4, {'en': 'Crosshole (CSL)', 'zh': '声波透射 CSL', 'th': 'Crosshole CSL'}),
        (5, {'en': 'Geotechnical', 'zh': '岩土工程', 'th': 'ธรณีเทคนิค'}),
        (6, {'en': 'Monitoring', 'zh': '工程监测', 'th': 'การติดตามตรวจสอบ'}),
    ]),
    ('steel', 'steel-procurement.html', [
        (1, {'en': 'Direct supply', 'zh': '直接供货', 'th': 'จัดหาโดยตรง'}),
        (2, {'en': 'Independent procurement', 'zh': '独立采购服务', 'th': 'จัดซื้ออิสระ'}),
    ]),
    ('cement', 'cement-mining-equipment.html', [
        (1, {'en': 'Plant engineering', 'zh': '水泥厂工程', 'th': 'วิศวกรรมโรงงาน'}),
        (2, {'en': 'Mineral processing', 'zh': '矿物加工', 'th': 'แปรรูปแร่'}),
        (3, {'en': 'Equipment & parts', 'zh': '设备与备件', 'th': 'อุปกรณ์และอะไหล่'}),
        (4, {'en': 'EP & EPC', 'zh': 'EP / EPC 项目', 'th': 'EP / EPC'}),
        (5, {'en': 'Modernization', 'zh': '改造优化', 'th': 'ปรับปรุงโรงงาน'}),
    ]),
    ('instruments', 'testing-instruments.html', [
        (1, {'en': 'RockSea pile testers', 'zh': '岩海基桩检测仪', 'th': 'เครื่องทดสอบเสาเข็ม RockSea'}),
        (2, {'en': 'Other equipment & accessories', 'zh': '其他设备及配件', 'th': 'เครื่องมือและอุปกรณ์เสริมอื่น ๆ'}),
        (3, {'en': 'Selection & technical support', 'zh': '选型与技术支持', 'th': 'การเลือกรุ่นและการสนับสนุนทางเทคนิค'}),
    ]),
    ('data', 'data-centers.html', [
        (1, {'en': 'Foundations', 'zh': '地基与桩基', 'th': 'ฐานราก'}),
        (2, {'en': 'Steel & racks', 'zh': '钢结构与管架', 'th': 'โครงเหล็กและราง'}),
        (3, {'en': 'Permits', 'zh': '图纸转化与报建', 'th': 'ใบอนุญาต'}),
        (4, {'en': 'Monitoring', 'zh': '扩建期监测', 'th': 'การติดตามระหว่างขยาย'}),
    ]),
]

MEDIA = {
    'testing': ('/assets/images/static-load-clean.webp', 560, 302, {
        'en': ('Reference', 'Static load reaction frame over test piles'),
        'zh': ('参考图', '堆载法静载试验配重与反力梁现场参考图'),
        'th': ('ภาพอ้างอิง', 'การทดสอบเสาเข็มด้วยน้ำหนักบรรทุกคงที่และคานรับแรง'),
    }),
    'steel': ('/assets/images/steel/steel-hero-photo-small.webp', 640, 427, {
        'en': ('Reference', 'Industrial steel columns, crane girders and roof trusses'),
        'zh': ('参考图', '工业厂房重型钢柱、吊车梁与屋面钢桁架'),
        'th': ('ภาพอ้างอิง', 'โครงสร้างเสาเหล็กอุตสาหกรรม คานเครน และโครงถักหลังคา'),
    }),
    'cement': ('/assets/images/enrichment/roller-press-hall-small.webp', 420, 386, {
        'en': ('Reference', 'High-pressure roller press and grinding mill drive station'),
        'zh': ('参考图', '水泥粉磨高压辊压机与传动平台'),
        'th': ('ภาพอ้างอิง', 'ชุดเครื่องอัดลูกกลิ้งแรงดันสูงและระบบขับเคลื่อนโรงงานปูน'),
    }),
    'instruments': ('/assets/images/rocksea/rs-wp-ii.webp', 610, 474, {
        'en': ('RockSea', 'RockSea RS-W(P) II low-strain pile integrity tester'),
        'zh': ('岩海 RockSea', '岩海 RS-W(P) II 低应变基桩动测仪'),
        'th': ('RockSea', 'เครื่องทดสอบความสมบูรณ์ของเสาเข็ม RockSea RS-W(P) II'),
    }),
    'data': ('/assets/images/data-centers/dc-campus-cutaway-960.webp', 960, 536, {
        'en': ('Concept', 'Engineering illustration of data center piles, hall steel, chillers and pipe rack'),
        'zh': ('概念图', '数据中心桩基、机房钢构、冷机与管廊工程示意图'),
        'th': ('ภาพแนวคิด', 'ภาพประกอบฐานราก โครงเหล็ก ระบบทำความเย็น และชั้นวางท่อของศูนย์ข้อมูล'),
    }),
}

UI = {
    'en': {
        'title': 'Engineering Services | AN-THAI Engineering',
        'desc': 'Foundation and engineering testing, structural steel, cement and mining plant engineering, test instruments and data center support in Thailand.',
        'h1': 'Services',
        'cards': {
            'testing': 'Testing & Engineering',
            'steel': 'Steel Structures',
            'cement': 'Cement & Mining',
            'instruments': 'Instruments',
            'data': 'Data Centers',
        },
        'home': 'Home', 'crumb': 'Services',
    },
    'zh': {
        'title': '工程业务 | 安泰工程 AN-THAI Engineering',
        'desc': '安泰工程在泰国提供的地基与工程检测、钢结构、水泥矿山工厂工程、检测仪器和数据中心配套服务。',
        'h1': '工程服务',
        'cards': {
            'testing': '工程检测',
            'steel': '钢结构',
            'cement': '水泥矿山',
            'instruments': '检测仪器',
            'data': '数据中心',
        },
        'home': '首页', 'crumb': '业务',
    },
    'th': {
        'title': 'บริการวิศวกรรม | AN-THAI Engineering',
        'desc': 'ทดสอบฐานรากและงานวิศวกรรม โครงสร้างเหล็ก วิศวกรรมโรงงานปูนซีเมนต์และเหมือง เครื่องมือทดสอบ และงานสนับสนุนดาต้าเซ็นเตอร์ในประเทศไทย',
        'h1': 'บริการวิศวกรรม',
        'cards': {
            'testing': 'ทดสอบวิศวกรรม',
            'steel': 'โครงสร้างเหล็ก',
            'cement': 'ปูนซีเมนต์และเหมือง',
            'instruments': 'เครื่องมือทดสอบ',
            'data': 'ดาต้าเซ็นเตอร์',
        },
        'home': 'หน้าแรก', 'crumb': 'บริการ',
    },
}


def prepare_shell(lang):
    dist = ROOT / 'dist'
    shell_path = dist / (f'{lang}/insights.html' if lang != 'en' else 'insights.html')
    if not shell_path.is_file():
        shell_path = ROOT / 'insights.html'
    shell = shell_path.read_text(encoding='utf-8')
    return shell.replace('../assets/', '/assets/').replace('./assets/', '/assets/')


def render(lang):
    import json
    ui = UI[lang]
    prefix = '' if lang == 'en' else f'/{lang}'
    lang_code = {'en': 'en', 'zh': 'zh-CN', 'th': 'th'}[lang]
    canon = f'{BASE}services/' if lang == 'en' else f'{BASE}{lang}/services/'

    cards = []
    for key, page, caps in CATS:
        name = ui['cards'][key]
        img_src, iw, ih, meta_by_lang = MEDIA[key]
        tag, alt = meta_by_lang[lang]
        chips = ''.join(
            f'<a class="d2-chip" href="{prefix}/{page}#cap-{n}">{e(labels[lang])}</a>' for n, labels in caps
        )
        cards.append(
            '<article class="d2-hub-card">'
            f'<a class="d2-hub-media" href="{prefix}/{page}">'
            f'<img src="{img_src}" alt="{e(alt)}" width="{iw}" height="{ih}" loading="lazy" decoding="async" />'
            f'<span class="d2-hub-tag">{e(tag)}</span>'
            '</a>'
            '<div class="d2-hub-body">'
            f'<a class="d2-hub-head" href="{prefix}/{page}">'
            f'<span class="d2-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">{ICONS[key]}</svg></span>'
            f'<span class="d2-hub-name">{e(name)}</span>'
            '<svg class="d2-hub-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
            '</a>'
            f'<div class="d2-chips">{chips}</div>'
            '</div>'
            '</article>'
        )

    main_html = (
        '<main id="main-content">'
        '<section class="d2-hub"><div class="container">'
        f'<h1>{e(ui["h1"])}</h1>'
        '<div class="d2-hub-grid">' + ''.join(cards) + '</div>'
        '</div></section>'
        '</main>'
    )

    shell_text = prepare_shell(lang)

    out = re.sub(r'<html lang="[^"]*">', f'<html lang="{lang_code}">', shell_text, count=1)
    out = re.sub(r'<main.*?</main>', lambda _: main_html, out, flags=re.S)
    out = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(ui["title"])}</title>', out)
    out = re.sub(r'<link rel="alternate"[^>]*>\s*', '', out)
    out = re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>', '', out)
    out = re.sub(r'<link rel="canonical"[^>]*>', '', out)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)

    def lbtn(code, label, lc, href, active):
        state = ' aria-current="true" aria-pressed="true"' if active else ' aria-pressed="false"'
        return (f'<a href="{href}" class="lang-btn" data-language="{code}" data-lang="{code.upper()}" '
                f'lang="{lc}" hreflang="{lc}"{state}>{label}</a>')

    lang_aria = {'en': 'Language', 'zh': '语言选择', 'th': 'เลือกภาษา'}.get(lang, 'Language')
    lang_nav = (
        f'<nav class="lang-switch" aria-label="{lang_aria}">'
        + lbtn('en', 'EN', 'en', '/services/index.html', lang == 'en')
        + lbtn('zh', '中文', 'zh-CN', '/zh/services/index.html', lang == 'zh')
        + lbtn('th', 'ไทย', 'th', '/th/services/index.html', lang == 'th')
        + '</nav>'
    )
    out = re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>', lambda _: lang_nav, out, flags=re.S)

    out = re.sub(r'(<a href="[^"]*insights/index\.html"[^>]*?) aria-current="page"', r'\1', out)
    def _mark(m):
        return re.sub(r'(<a href="[^"]*services/index\.html"(?![^>]*aria-current)[^>]*?)>', r'\1 aria-current="page">', m.group(0))
    out = re.sub(r'<nav class="m-tabs".*?</nav>', _mark, out, flags=re.S)
    out = out.replace('id="desktopServicesBtn"', 'id="desktopServicesBtn"')

    alt_links = (
        f'<link rel="alternate" hreflang="en" href="{BASE}services/" />'
        f'<link rel="alternate" hreflang="zh-CN" href="{BASE}zh/services/" />'
        f'<link rel="alternate" hreflang="th" href="{BASE}th/services/" />'
        f'<link rel="alternate" hreflang="x-default" href="{BASE}services/" />'
    )
    graph = [
        {'@type': 'CollectionPage', 'name': ui['h1'], 'description': ui['desc'], 'url': canon, 'inLanguage': lang_code},
        {
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': ui['home'], 'item': BASE if lang == 'en' else f'{BASE}{lang}/'},
                {'@type': 'ListItem', 'position': 2, 'name': ui['crumb'], 'item': canon},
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


def generate():
    dist = ROOT / 'dist'
    for lang, path in [
        ('en', dist / 'services' / 'index.html'),
        ('zh', dist / 'zh' / 'services' / 'index.html'),
        ('th', dist / 'th' / 'services' / 'index.html'),
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)
        html = '\n'.join(line.rstrip() for line in render(lang).splitlines()) + '\n'
        path.write_text(html, encoding='utf-8')
        if lang == 'en':
            (ROOT / 'services').mkdir(exist_ok=True)
            (ROOT / 'services' / 'index.html').write_text(html, encoding='utf-8')
    print('PASS: services hub compiled to dist/services/, dist/zh/services/, dist/th/services/')


if __name__ == '__main__':
    generate()
