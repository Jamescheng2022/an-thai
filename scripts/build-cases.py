"""Build clean V1.0 Engineering Capabilities / Cases landing routes (hiding undisclosed external records)."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://an-thai.com/'
e = escape

LANGS = [
    ('en', 'en', 'EN', 'EN', ''),
    ('zh', 'zh-CN', 'ZH', '中文', '/zh'),
    ('th', 'th', 'TH', 'ไทย', '/th'),
]

LOCALE_UI = {
    'en': {
        'title': 'Engineering Experience | AN-THAI Engineering',
        'desc': 'AN-THAI engineering experience across foundation testing, structural steel supply and procurement, cement and mining projects, and testing equipment.',
        'eyebrow': 'ENGINEERING EXPERIENCE',
        'h1': 'Experience, Technology & Project Solutions',
        'lead': 'Explore our engineering disciplines, field testing capabilities, industrial equipment solutions and technical resources. Contact our team to discuss relevant project experience, technical documentation and solutions for your specific requirements.',
        'disciplinesTitle': 'Engineering Disciplines',
        'disciplines': [
            ('/testing.html', '/assets/images/static-load-clean.webp', 560, 302, '01 · Testing & Engineering Services', 'Foundation testing (SLT axial compression ASTM D1143, uplift D3689, lateral D3966; PDA D4945, PIT, CSL), borehole GI, monitoring, Thai PE permit adaptation and owner-side QA.', 'Explore Testing Services →', 'Brochure photo'),
            ('/steel-procurement.html', '/assets/images/steel/steel-hero-photo.webp', 1440, 960, '02 · Steel Structures & Procurement', 'Direct supply or buyer-side independent procurement with EN 10204 3.1 MTC traceability, Tekla detailing, AWS D1.1 NDT and international delivery.', 'Explore Steel Solutions →', 'Reference photo'),
            ('/cement-mining-equipment.html', '/assets/images/enrichment/roller-press-hall.webp', 555, 510, '03 · Cement & Mining Engineering', 'Crushing and grinding circuits (VRM, ball mills, roller presses), overland belt conveyors, EP/EPC delivery, plant upgrades and wear spares.', 'Explore Industrial Projects →', 'Reference photo'),
            ('/testing-instruments.html', '/assets/images/enrichment/geotech-cpt-lab.webp', 1024, 801, '04 · Testing & Measurement Equipment', 'Static reaction jacks and load cells, PDA/PIT/CSL pile testers, LVDT displacement datums, inclinometers, piezometers and DAQ support.', 'Explore Equipment →', 'Reference photo'),
        ],
        'credTitle': 'Technical Documentation',
        'credBody': 'Direct client project records remain protected under bilateral NDA unless published with written client authorization. Sanitized method statements, reporting templates and scope references are available directly through our Bangkok engineering desk.',
        'credBtn': 'Discuss Project Scope →',
        'credWa': 'WhatsApp +66 90 292 1749',
        'credWeChat': 'WeChat QR',
        'viewDetail': 'View Technical Record →',
        'askSimilar': 'Discuss Similar Scope',
        'srcLabel': 'Reference:',
        'detailBack': '← Back to Capabilities',
        'detailAttrWarn': 'Attribution:',
        'detailOrg': 'Entity',
        'detailSvc': 'Engineering Discipline',
        'detailLocYr': 'Location / Year',
        'detailStd': 'Standards',
        'detailSrc': 'Reference',
        'detailImgCheck': 'Visual Type',
        'detailImgPass': 'Representative Engineering Visual',
        'detailSummaryH': '1. Summary',
        'detailScopeH': '2. Engineering Specifications',
        'detailDelivH': '3. Scope & Deliverables',
        'extTitle': 'Let’s Discuss Your Next Project',
        'extBody': 'Reach our Bangkok team for testing, structural steel, industrial equipment or engineering project requirements.',
        'extBtn': 'Request Scope Review / Quotation →',
        'extTestBtn': 'Testing & Engineering Services',
        'extSteelBtn': 'Steel Structures & Procurement',
    },
    'zh': {
        'title': '工程经验 | 安泰工程 AN-THAI Engineering',
        'desc': '安泰工程的工程经验覆盖桩基检测、钢结构供货与采购、水泥与矿山项目以及检测设备。',
        'eyebrow': '工程经验',
        'h1': '经验、技术与项目方案',
        'lead': '了解我们的工程专业、现场检测能力、工业设备方案及技术资源。欢迎与我们的团队讨论相关项目经验、技术文件及项目需求。',
        'disciplinesTitle': '工程专业领域',
        'disciplines': [
            ('/zh/testing.html', '/assets/images/static-load-clean.webp', 560, 302, '01 · 检测与工程技术服务', '桩基检测（静载轴向抗压 ASTM D1143 / 抗拔 D3689 / 水平 D3966、高应变 D4945、PIT、CSL）、岩土勘察、监测、泰国 PE 设计转化及业主方 QA。', '了解检测服务 →', '宣传册照片'),
            ('/zh/steel-procurement.html', '/assets/images/steel/steel-hero-photo.webp', 1440, 960, '02 · 钢结构与采购', '直接供货或买方独立采购，涵盖 Tekla 深化、EN 10204 3.1 材质可追溯、AWS D1.1 NDT 检验及国际交付。', '了解钢构方案 →', '参考照片'),
            ('/zh/cement-mining-equipment.html', '/assets/images/enrichment/roller-press-hall.webp', 555, 510, '03 · 水泥与矿山工程', '破碎筛分、立磨/球磨/辊压机粉磨系统、长距离带式输送机、EP/EPC 交付、工厂改造与耐磨备件。', '了解工业项目 →', '参考照片'),
            ('/zh/testing-instruments.html', '/assets/images/enrichment/geotech-cpt-lab.webp', 1024, 801, '04 · 检测与测量设备', '静载液压加载与荷载传感器、PDA/PIT/CSL 基桩测试主机、LVDT 位移、阵列测斜仪、孔隙水压力计及 DAQ 技术支持。', '了解设备 →', '参考照片'),
        ],
        'credTitle': '技术文件',
        'credBody': '直接合同项目资料受双向保密协议保护，未获书面授权前不对外公开；可直接联系曼谷工程团队获取脱敏施工方案、报告模板与技术范围文件。',
        'credBtn': '提交项目需求沟通 →',
        'credWa': 'WhatsApp +66 90 292 1749',
        'credWeChat': '微信扫码',
        'viewDetail': '查看技术说明 →',
        'askSimilar': '咨询同类工程支持',
        'srcLabel': '参考来源：',
        'detailBack': '← 返回能力目录',
        'detailAttrWarn': '执行主体说明：',
        'detailOrg': '记录实体',
        'detailSvc': '工程学科分类',
        'detailLocYr': '项目地点 / 年份',
        'detailStd': '涉及标准 / 规范',
        'detailSrc': '参考来源',
        'detailImgCheck': '图片属性',
        'detailImgPass': '代表性工程摄影图',
        'detailSummaryH': '一、工程概述',
        'detailScopeH': '二、技术参数',
        'detailDelivH': '三、交付范围',
        'extTitle': '让我们讨论您的下一个项目',
        'extBody': '欢迎联系曼谷团队，讨论检测、钢结构、工业设备或工程项目需求。',
        'extBtn': '提交项目需求 →',
        'extTestBtn': '检测与工程技术服务',
        'extSteelBtn': '钢结构与采购',
    },
    'th': {
        'title': 'ประสบการณ์วิศวกรรม | AN-THAI Engineering',
        'desc': 'ประสบการณ์วิศวกรรมของ AN-THAI ครอบคลุมการทดสอบฐานราก การจัดหาโครงสร้างเหล็ก โครงการปูนซีเมนต์และเหมืองแร่ และอุปกรณ์ทดสอบ',
        'eyebrow': 'ประสบการณ์วิศวกรรม',
        'h1': 'ประสบการณ์ เทคโนโลยี และโซลูชันโครงการ',
        'lead': 'สำรวจสาขาวิศวกรรม ความสามารถในการทดสอบภาคสนาม โซลูชันอุปกรณ์อุตสาหกรรม และทรัพยากรทางเทคนิคของเรา ติดต่อทีมงานเพื่อหารือประสบการณ์ เอกสารเทคนิค และแนวทางที่เหมาะกับโครงการของคุณ',
        'disciplinesTitle': 'สาขางานวิศวกรรม',
        'disciplines': [
            ('/th/testing.html', '/assets/images/static-load-clean.webp', 560, 302, '01 · บริการทดสอบและวิศวกรรม', 'ทดสอบฐานราก (SLT แรงอัดตามแนวแกน ASTM D1143 / แรงถอน D3689 / แรงด้านข้าง D3966, PDA D4945, PIT, CSL) เจาะสำรวจดิน ติดตามงาน ปรับแบบวิศวกรไทยและ QA เจ้าของโครงการ', 'ดูบริการทดสอบ →', 'ภาพจากโบรชัวร์'),
            ('/th/steel-procurement.html', '/assets/images/steel/steel-hero-photo.webp', 1440, 960, '02 · โครงสร้างเหล็กและการจัดหา', 'จัดหาตรงหรือจัดหาอิสระ พร้อมตรวจสอบย้อนกลับ EN 10204 3.1 MTC งาน Tekla การตรวจ AWS D1.1 NDT และการส่งมอบ', 'ดูโซลูชันโครงสร้างเหล็ก →', 'ภาพอ้างอิง'),
            ('/th/cement-mining-equipment.html', '/assets/images/enrichment/roller-press-hall.webp', 555, 510, '03 · วิศวกรรมปูนซีเมนต์และเหมืองแร่', 'ระบบบดย่อยและวงจรบด (VRM, บอลมิลล์, โรลเลอร์เพรส) สายพานลำเลียง EP/EPC ปรับปรุงโรงงานและอะไหล่ทนสึก', 'ดูโครงการอุตสาหกรรม →', 'ภาพอ้างอิง'),
            ('/th/testing-instruments.html', '/assets/images/enrichment/geotech-cpt-lab.webp', 1024, 801, '04 · เครื่องมือทดสอบและวัด', 'แม่แรงและโหลดเซลล์ทดสอบสถิต ระบบ PDA/PIT/CSL เซนเซอร์ LVDT อินคลิโนมิเตอร์ พิโซมิเตอร์ และ DAQ', 'ดูอุปกรณ์ →', 'ภาพอ้างอิง'),
        ],
        'credTitle': 'เอกสารทางเทคนิค',
        'credBody': 'บันทึกโครงการของลูกค้าอยู่ภายใต้ข้อตกลง NDA และจะไม่เผยแพร่โดยไม่ได้รับอนุญาตเป็นลายลักษณ์อักษร สามารถติดต่อทีมวิศวกรกรุงเทพฯ เพื่อขอเอกสารวิธีทำงานที่ตัดข้อมูลลับ (sanitized) แม่แบบรายงาน และขอบเขตอ้างอิงได้โดยตรง',
        'credBtn': 'ปรึกษาขอบเขตโครงการ →',
        'credWa': 'WhatsApp +66 90 292 1749',
        'credWeChat': 'WeChat QR',
        'viewDetail': 'ดูรายละเอียด →',
        'askSimilar': 'สอบถามขอบเขตงาน',
        'srcLabel': 'ข้อมูลอ้างอิง:',
        'detailBack': '← กลับสู่หน้ารวมขีดความสามารถ',
        'detailAttrWarn': 'ข้อมูลขอบเขต:',
        'detailOrg': 'หน่วยงาน',
        'detailSvc': 'สาขาวิศวกรรม',
        'detailLocYr': 'สถานที่ / ปี',
        'detailStd': 'มาตรฐานอ้างอิง',
        'detailSrc': 'แหล่งข้อมูล',
        'detailImgCheck': 'ประเภทภาพ',
        'detailImgPass': 'ภาพประกอบงานวิศวกรรม',
        'detailSummaryH': '1. สรุปข้อมูล',
        'detailScopeH': '2. ข้อมูลจำเพาะทางวิศวกรรม',
        'detailDelivH': '3. ขอบเขตการส่งมอบ',
        'extTitle': 'มาหารือโครงการถัดไปของคุณ',
        'extBody': 'ติดต่อทีมกรุงเทพฯ สำหรับงานทดสอบ โครงสร้างเหล็ก อุปกรณ์อุตสาหกรรม หรือความต้องการด้านโครงการวิศวกรรม',
        'extBtn': 'ปรึกษาขอบเขตงานวิศวกรรม →',
        'extTestBtn': 'บริการทดสอบและวิศวกรรม',
        'extSteelBtn': 'โครงสร้างเหล็กและการจัดหา',
    },
}


def load_i18n():
    raw = (ROOT / 'assets/js/i18n-data.js').read_text(encoding='utf-8')
    return json.loads(raw.split('window.ANTHAI_I18N =', 1)[1].rstrip(';\n '))


def page_url(lang, subpath):
    prefix = '' if lang == 'en' else lang + '/'
    return f'{BASE}{prefix}cases/' if subpath == 'index.html' else f'{BASE}{prefix}cases/{subpath}'


def build_shell(lang, lang_code, lang_upper, subpath, title, desc, body_html, schemas, i18n):
    prefix = '' if lang == 'en' else f'/{lang}'
    canon = page_url(lang, subpath)
    alt_links = ''.join(
        f'<link rel="alternate" hreflang="{lc}" href="{page_url(l, subpath)}" />'
        for l, lc, _, _, _ in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{page_url("en", subpath)}" />'

    lang_btns = ''.join(
        f'<a href="{p}/cases/{subpath}" class="lang-btn" data-language="{l}" data-lang="{lu}" lang="{lc}" hreflang="{lc}"'
        + (' aria-current="true" aria-pressed="true"' if l == lang else ' aria-pressed="false"')
        + f'>{lbl}</a>'
        for l, lc, lu, lbl, p in LANGS
    )

    tr = lambda k, fallback: e(i18n.get(lang_upper, {}).get(k, fallback))
    lang_label = {'en': 'Language', 'zh': '语言', 'th': 'ภาษา'}[lang]
    schemas_json = json.dumps(schemas, ensure_ascii=False).replace('<', '\\u003c')

    return f'''<!DOCTYPE html>
<html lang="{lang_code}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{canon}" />
  {alt_links}
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="{ {'en':'en_TH','zh':'zh_CN','th':'th_TH'}[lang] }" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{canon}" />
  <meta property="og:image" content="https://an-thai.com/assets/images/hero-field.webp" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" type="image/png" href="/assets/images/brand-logo.png" />
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png" />
  <script>(function(){{try{{var d=document;d.documentElement.setAttribute('data-theme','blueprint');if(location.protocol!=='file:'){{var l=function(){{var s=d.createElement('script');s.src='/assets/themes/motion-core.js';d.head.appendChild(s);}};if(d.readyState!=='loading')l();else d.addEventListener('DOMContentLoaded',l);}}}}catch(e){{}}}})();</script>
  <link rel="stylesheet" href="/assets/css/styles.css" />
  <link rel="stylesheet" href="/assets/css/mobile-ux.css" />
  <link rel="stylesheet" href="/assets/css/portfolio-v1.css" />
  <script type="application/ld+json">{schemas_json}</script>
</head>
<body>
  <a href="#main-content" class="skip-link">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a href="{prefix}/index.html" data-page-id="home" class="brand">
        <span class="brand-mark"><img src="/assets/images/brand-logo.webp" alt="AN-THAI" width="34" height="34" decoding="async" /></span>
        <span>
          <span class="brand-name">AN-THAI<span class="m-brand-suffix"> ENGINEERING</span></span>
          <span class="brand-sub" data-i18n="brandSub">{tr("brandSub", "THAILAND · SUBSTRUCTURE TO SUPERSTRUCTURE")}</span>
        </span>
      </a>

      <nav class="nav-desktop" aria-label="Main navigation">
        <a href="{prefix}/index.html" data-page-id="home" data-i18n="navHome">{tr("navHome", "Home")}</a>
        <div class="nav-dropdown" data-services-dropdown>
          <button type="button" class="nav-drop-btn" id="desktopServicesBtn" aria-expanded="false" aria-controls="desktopServicesMenu" aria-haspopup="true">
            <span data-i18n="navServices">{tr("navServices", "Services")}</span>
            <span class="nav-drop-caret" aria-hidden="true">▼</span>
          </button>
          <div id="desktopServicesMenu" class="nav-drop-menu" hidden role="menu">
            <a href="{prefix}/testing.html" role="menuitem" data-page-id="testing">
              <span data-i18n="svcMenu1">{tr("svcMenu1", "Testing & Engineering Services")}</span>
              <span class="nav-drop-sub">/testing.html</span>
            </a>
            <a href="{prefix}/steel-procurement.html" role="menuitem" data-page-id="steel">
              <span data-i18n="svcMenu2">{tr("svcMenu2", "Steel Structures & Procurement")}</span>
              <span class="nav-drop-sub">/steel-procurement.html</span>
            </a>
            <a href="{prefix}/cement-mining-equipment.html" role="menuitem" data-page-id="powder">
              <span data-i18n="svcMenu3">{tr("svcMenu3", "Cement & Mining Engineering")}</span>
              <span class="nav-drop-sub">/cement-mining-equipment.html</span>
            </a>
            <a href="{prefix}/testing-instruments.html" role="menuitem" data-page-id="instruments">
              <span data-i18n="svcMenu4">{tr("svcMenu4", "Testing & Measurement Equipment")}</span>
              <span class="nav-drop-sub">/testing-instruments.html</span>
            </a>
            <a href="{prefix}/data-centers.html" role="menuitem" data-page-id="data-centers">
              <span data-i18n="svcMenu5">{tr("svcMenu5", "Data Center Infrastructure")}</span>
              <span class="nav-drop-sub">/data-centers.html</span>
            </a>
          </div>
        </div>
        <a href="{prefix}/insights/index.html" data-page-id="insights" data-i18n="navInsights">{tr("navInsights", "Insights")}</a>
        <a href="{prefix}/about.html" data-page-id="about" data-i18n="navAbout">{tr("navAbout", "About")}</a>
        <a href="{prefix}/contact.html" data-page-id="contact" data-i18n="navContact">{tr("navContact", "Contact")}</a>
      </nav>

      <div class="header-controls">
        <nav class="lang-switch" aria-label="{lang_label}">{lang_btns}</nav>
        <a class="header-contact" href="{prefix}/contact.html#enquiry-form">
          <span id="headerDeskLabel" data-i18n="deskBtnOffline">{tr("deskBtnOffline", "Contact Our Team")}</span>
        </a>
        <a class="m-search-btn" href="{prefix}/insights/index.html#search" data-i18n-aria="d2Search" aria-label="{tr("d2Search", "Search insights")}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg></a>
        <button id="mobileMenuBtn" type="button" class="menu-toggle" data-i18n-aria="d2Menu" aria-label="{tr("d2Menu", "Menu")}" aria-expanded="false" aria-controls="mobileNav"><svg class="m-bars" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18"/></svg><svg class="m-x" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button>
      </div>
    </div>

    <nav id="mobileNav" class="mobile-nav" aria-label="Mobile navigation">
      <div class="m-menu-lang" id="mobileLangMount"><span data-i18n="d2Language">{tr("d2Language", "Language")}</span></div>
      <a href="{prefix}/index.html" data-page-id="home" data-i18n="navHome">{tr("navHome", "Home")}</a>
      <button type="button" id="mobileServicesBtn" class="mobile-acc-btn" aria-expanded="false" aria-controls="mobileServicesPanel">
        <span data-i18n="navServices">{tr("navServices", "Services")}</span>
        <span class="nav-drop-caret" aria-hidden="true">▼</span>
      </button>
      <div id="mobileServicesPanel" class="mobile-acc-panel" hidden>
        <a href="{prefix}/testing.html" data-page-id="testing" data-i18n="svcMenu1">{tr("svcMenu1", "Testing & Engineering Services")}</a>
        <a href="{prefix}/steel-procurement.html" data-page-id="steel" data-i18n="svcMenu2">{tr("svcMenu2", "Steel Structures & Procurement")}</a>
        <a href="{prefix}/cement-mining-equipment.html" data-page-id="powder" data-i18n="svcMenu3">{tr("svcMenu3", "Cement & Mining Engineering")}</a>
        <a href="{prefix}/testing-instruments.html" data-page-id="instruments" data-i18n="svcMenu4">{tr("svcMenu4", "Testing & Measurement Equipment")}</a>
        <a href="{prefix}/data-centers.html" data-page-id="data-centers" data-i18n="svcMenu5">{tr("svcMenu5", "Data Center Infrastructure")}</a>
      </div>
      <a href="{prefix}/insights/index.html" data-page-id="insights" data-i18n="navInsights">{tr("navInsights", "Insights")}</a>
      <a href="{prefix}/about.html" data-page-id="about" data-i18n="navAbout">{tr("navAbout", "About")}</a>
      <a href="{prefix}/contact.html" data-page-id="contact" data-i18n="navContact">{tr("navContact", "Contact")}</a>
      <div class="m-menu-extra">
        <a href="{prefix}/brochures.html" data-page-id="brochures" data-i18n="d2NavBrochures">{tr("d2NavBrochures", "Brochures")}</a>
        <a href="{prefix}/updates/index.html" data-page-id="updates" data-i18n="d2NavUpdates">{tr("d2NavUpdates", "Updates")}</a>
      </div>
    </nav>
  </header>

  <main id="main-content">
    {body_html}

    <footer class="site-footer">
      <div class="container">
        <div class="footer-row">
          <span class="footer-brand">
            <span class="brand-mark"><img src="/assets/images/brand-logo.webp" alt="AN-THAI" width="28" height="28" loading="lazy" decoding="async" /></span>
            <strong style="font-size:13px;">AN-THAI ENGINEERING COMPANY LIMITED</strong>
          </span>
          <div class="mono" style="display:flex;flex-wrap:wrap;gap:14px;font-size:12px;">
            <a href="{prefix}/insights/index.html" data-i18n="navInsights">{tr("navInsights", "Insights")}</a>
            <a href="tel:+66902921749">+66 90 292 1749</a>
            <a href="mailto:info@an-thai.com">info@an-thai.com</a>
            <a href="https://wa.me/66902921749" target="_blank" rel="noopener noreferrer">WhatsApp</a>
            <a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow">LINE</a>
            <a href="{prefix}/contact.html#direct-qr" data-i18n="navWeChatQr">{tr("navWeChatQr", "WeChat")}</a>
          </div>
        </div>
        <div class="footer-summary" data-i18n="footerBusinessSummary">{tr("footerBusinessSummary", "Engineering services, structural steel, industrial equipment and engineering project delivery.")}</div>
        <div class="footer-bottom">
          <span data-i18n="footerCopy">{tr("footerCopy", "© 2026 AN-THAI Engineering Company Limited")}</span>
          <span class="footer-meta-links">
            <span data-i18n="footerOfficeAddr">{tr("footerOfficeAddr", "1339 Arwan Building, Pracharat 1 Rd, Wongsawang, Bangsue District, Bangkok 10800, Thailand")}</span>
            <span aria-hidden="true">·</span>
            <a href="{prefix}/about.html#credentials" data-i18n="footerCredLink">{tr("footerCredLink", "COE 3201/68 · DBD 0105568029775")}</a>
            <span aria-hidden="true">·</span>
            <a href="https://coe.or.th/" target="_blank" rel="noopener noreferrer" data-i18n="footerCoeLink">{tr("footerCoeLink", "COE Portal")}</a>
            <span aria-hidden="true">·</span>
            <a href="https://datawarehouse2.dbd.go.th/" target="_blank" rel="noopener noreferrer" data-i18n="footerDbdLink">{tr("footerDbdLink", "DBD Portal")}</a>
          </span>
        </div>
      </div>
    </footer>
  </main>

  <a class="m-fab" href="{prefix}/contact.html#enquiry-form" data-page-id="contact-fab" aria-label="{tr("d2Contact", "Contact AN-THAI")}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 5h14a1 1 0 011 1v9a1 1 0 01-1 1h-8l-4 4v-4H5a1 1 0 01-1-1V6a1 1 0 011-1z"/></svg><span data-i18n="d2Contact">{tr("d2Contact", "Contact AN-THAI")}</span></a>

  <nav class="m-tabs" aria-label="Primary">
    <a href="{prefix}/index.html" data-page-id="home"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/></svg><span data-i18n="navHome">{tr("navHome", "Home")}</span></a>
    <a href="{prefix}/services/index.html" data-page-id="services"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="4" y="4" width="6.5" height="6.5"/><rect x="13.5" y="4" width="6.5" height="6.5"/><rect x="4" y="13.5" width="6.5" height="6.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5"/></svg><span data-i18n="d2NavServices">{tr("d2NavServices", "Services")}</span></a>
    <a href="{prefix}/insights/index.html" data-page-id="insights"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></svg><span data-i18n="d2NavDiscover">{tr("d2NavDiscover", "Discover")}</span></a>
  </nav>

  <div class="bottom-bar" role="region" aria-label="Direct inquiry bar">
    <div class="container bottom-bar-inner">
      <div class="bottom-bar-text">
        <span id="bottomBarStatusText" data-i18n="bottomBarOffline">{tr("bottomBarOffline", "Direct Engineering Inquiry · info@an-thai.com · +66 90 292 1749")}</span>
      </div>
      <button id="bottomBarDeskBtn" type="button" class="btn btn-dark" style="padding:7px 14px;font-size:11px;flex-shrink:0;" data-open-desk="" data-i18n="bottomBarBtnOffline">{tr("bottomBarBtnOffline", "Request a Quote / Inquiry →")}</button>
    </div>
  </div>

  <div id="deskDrawer" class="drawer-backdrop" role="dialog" aria-modal="true" aria-labelledby="drawerHeading" aria-hidden="true">
    <div class="drawer-panel">
      <div class="drawer-header">
        <div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span id="drawerHeading" style="font-weight:800;font-size:14px;" data-i18n="drawerTitle">{tr("drawerTitle", "AN-THAI")}</span>
          </div>
          <div id="drawerStatusText" class="drawer-subtitle" data-i18n="drawerStatusOffline">{tr("drawerStatusOffline", "Direct Structured Inquiry · Bangkok Engineering Team")}</div>
        </div>
        <div class="drawer-header-actions">
          <button id="drawerCloseBtn" type="button" class="drawer-close" data-i18n-aria="drawerCloseAria" aria-label="Close drawer"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg></button>
        </div>
      </div>
      <div class="drawer-body">
        <div id="drawerOfflineView" class="drawer-stack">
          <div class="notice-box is-neutral">
            <strong style="display:block;margin-bottom:4px;" data-i18n="drawerOfflineTitle">{tr("drawerOfflineTitle", "Send a Structured Technical Brief")}</strong>
            <span data-i18n="drawerOfflineBody">{tr("drawerOfflineBody", "Complete this structured brief to open an email to info@an-thai.com, reach us via WhatsApp (+66 90 292 1749), or copy your specification brief.")}</span>
          </div>
          <div class="field">
            <label for="drawerRoute" data-i18n="fRoute">{tr("fRoute", "Business Unit")}</label>
            <select id="drawerRoute">
              <option value="01 Testing & Engineering Services" data-i18n="fRoute1">{tr("fRoute1", "Testing & Engineering Services")}</option>
              <option value="02 Steel Structures & Procurement" data-i18n="fRoute2">{tr("fRoute2", "Steel Structures & Procurement")}</option>
              <option value="03 Cement & Mining Engineering" data-i18n="fRoute3">{tr("fRoute3", "Cement & Mining Engineering")}</option>
              <option value="04 Testing & Measurement Equipment" data-i18n="fRoute4">{tr("fRoute4", "Testing & Measurement Equipment")}</option>
              <option value="Data Center Infrastructure" data-i18n="fRoute5">{tr("fRoute5", "Data Center Infrastructure")}</option>
            </select>
          </div>
          <div class="field"><label for="drawerLoc" data-i18n="fLoc">{tr("fLoc", "Project Location")}</label><input id="drawerLoc" type="text" data-i18n-ph="fLocPh" placeholder="{tr("fLocPh", "Rayong EEC / Bangkok / Port")}" /></div>
          <div class="field"><label for="drawerContact" data-i18n="fContact">{tr("fContact", "Email or Phone / WhatsApp *")}</label><input id="drawerContact" type="text" data-i18n-ph="fContactPh" placeholder="{tr("fContactPh", "name@company.com / +66...")}" /></div>
          <div class="field"><label for="drawerNotes" data-i18n="fNotes">{tr("fNotes", "Technical Requirements & Schedule *")}</label><textarea id="drawerNotes" rows="3" data-i18n-ph="fNotesPh" placeholder="{tr("fNotesPh", "Standards, drawing status, or target timeline...")}"></textarea></div>
          <div id="drawerFeedback" class="notice-box" hidden role="status" aria-live="polite"></div>
          <button id="drawerEmailBtn" type="button" class="btn btn-accent btn-full" data-i18n="drawerSendEmail">{tr("drawerSendEmail", "Open Email (info@an-thai.com) →")}</button>
          <button id="drawerCopyBtn" type="button" class="btn btn-outline btn-full" data-i18n="drawerCopyBrief">{tr("drawerCopyBrief", "Copy Structured Brief")}</button>
          <div class="drawer-channels">
            <div class="drawer-channels-label" data-i18n="drawerChannelsTitle">{tr("drawerChannelsTitle", "Direct Channels · Scan or Tap")}</div>
            <div class="drawer-msg-links">
              <a href="https://wa.me/66902921749" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp" style="padding:7px 10px;font-size:11px;">WhatsApp</a>
              <a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow" class="btn btn-line" style="padding:7px 10px;font-size:11px;">LINE</a>
            </div>
            <div class="drawer-qr-grid">
              <a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow" class="qr-mini-card">
                <div class="qr-mini-frame"><img src="/assets/images/contact-line-qr.webp" alt="LINE QR code for AN-THAI Engineering" width="600" height="600" loading="lazy" /></div>
                <span class="qr-mini-title">LINE</span>
                <span class="qr-mini-sub" data-i18n="lineActionLabel">{tr("lineActionLabel", "Open LINE →")}</span>
              </a>
              <a href="/assets/images/contact-wechat-qr.webp" target="_blank" rel="noopener noreferrer" class="qr-mini-card">
                <div class="qr-mini-frame"><img src="/assets/images/contact-wechat-qr.webp" alt="WeChat QR code for AN-THAI Engineering (James2021)" width="600" height="600" loading="lazy" /></div>
                <span class="qr-mini-title"><span data-i18n="wechatLabel">{tr("wechatLabel", "WeChat")}</span> · James2021</span>
                <span class="qr-mini-sub" data-i18n="qrWechatHint">{tr("qrWechatHint", "Scan QR in WeChat")}</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/sr-bridge-mock.js"></script>
  <script src="/assets/js/sourcerating-embed-adapter.js"></script>
  <script src="/assets/js/site.js"></script>
</body>
</html>'''


def build_capabilities_body(lang):
    ui = LOCALE_UI[lang]
    prefix = '' if lang == 'en' else f'/{lang}'
    cards = ''.join(
        f'<article class="case-card">'
        f'<div>'
        f'<div class="case-card-media">'
        f'<img src="{img}" alt="{e(title)}" width="{w}" height="{h}" loading="lazy" />'
        + (f'<span class="thumb-note">{e(note)}</span>' if note else '')
        + f'</div>'
        f'<div class="case-card-body">'
        f'<h3 class="h3" style="margin:0;"><a href="{href}">{e(title)}</a></h3>'
        f'<p class="muted" style="font-size:13px;margin:0;line-height:1.55;">{e(summary)}</p>'
        + f'</div>'
        f'</div>'
        f'<div class="case-card-footer">'
        f'<a href="{href}" class="unit-link">{e(cta)}</a>'
        f'</div>'
        f'</article>'
        for href, img, w, h, title, summary, cta, note in ui['disciplines']
    )

    return f'''<section class="section">
      <div class="container cases-shell">
        <div style="max-width:780px;">
          <h1 class="h2" style="font-size:clamp(26px,4vw,38px);margin-top:0;">{e(ui["h1"])}</h1>
          <p class="muted" style="margin-top:8px;">{e(ui["lead"])}</p>
        </div>

        <div>
          <h2 class="h3" style="margin-bottom:12px;">{e(ui["disciplinesTitle"])}</h2>
          <div class="grid-2">{cards}</div>
        </div>

        <div class="team-extension-box">
          <h2 class="h3">{e(ui["credTitle"])}</h2>
          <p class="muted" style="font-size:13px;margin:0;">{e(ui["credBody"])}</p>
          <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:6px;">
            <a href="{prefix}/contact.html" class="btn btn-accent">{e(ui["credBtn"])}</a>
            <a href="https://wa.me/66902921749" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp">{e(ui["credWa"])}</a>
            <a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow" class="btn btn-line">LINE</a>
            <a href="{prefix}/contact.html#direct-qr" class="btn btn-outline">{e(ui["credWeChat"])}</a>
          </div>
        </div>
      </div>
    </section>'''


def valid_https_url(raw):
    if not isinstance(raw, str) or not raw.startswith('https://'):
        return False
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in raw):
        return False
    try:
        p = urlsplit(raw)
        _ = p.port
        return p.scheme == 'https' and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False


def is_publicly_cleared(item):
    if item.get('status') != 'published_reference':
        return False
    if item.get('verified') is not True or item.get('publicCleared') is not True:
        return False
    slug = item.get('slug', '')
    if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        return False
    img = item.get('imageEvidence', {})
    if img.get('commercialRightsApproved') is not True:
        return False
    if type(img.get('displayWidth')) is not int or img['displayWidth'] <= 0:
        return False
    if type(img.get('displayHeight')) is not int or img['displayHeight'] <= 0:
        return False
    if not valid_https_url(item.get('sourceUrl')):
        return False
    return True


def generate():
    dist = ROOT / 'dist'
    data = json.loads((ROOT / 'content/cases.json').read_text(encoding='utf-8'))
    cleared_items = [x for x in data['items'] if is_publicly_cleared(x)]
    i18n = load_i18n()

    tpl_dist = dist / 'cases/case-template.html'
    if tpl_dist.exists():
        tpl_dist.unlink()

    # Keep dist/content clean when no external/direct cases are cleared for public display
    assert len(cleared_items) == 0, 'Expected 0 cleared cases for V1.0 customer-only release'

    sitemap_path = dist / 'sitemap.xml' if (dist / 'sitemap.xml').is_file() else ROOT / 'sitemap.xml'
    sitemap = sitemap_path.read_text(encoding='utf-8')

    org_schema_base = {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        'name': 'AN-THAI Engineering Company Limited',
        'url': 'https://an-thai.com/',
        'email': 'info@an-thai.com',
        'telephone': '+66-90-292-1749',
    }

    generated_count = 0
    for lang, lang_code, lang_upper, _, _ in LANGS:
        ui = LOCALE_UI[lang]
        out_dir = (dist / 'cases') if lang == 'en' else (dist / lang / 'cases')
        out_dir.mkdir(parents=True, exist_ok=True)
        idx_html = build_shell(
            lang, lang_code, lang_upper, 'index.html',
            ui['title'], ui['desc'], build_capabilities_body(lang),
            [org_schema_base, {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': ui['h1'], 'inLanguage': lang_code, 'url': page_url(lang, 'index.html')}],
            i18n,
        )
        (out_dir / 'index.html').write_text(idx_html, encoding='utf-8')
        generated_count += 1
        if lang == 'en':
            (ROOT / 'cases/index.html').write_text(idx_html, encoding='utf-8')

        # Projects are hidden until real cases exist: keep the route, omit it from the sitemap.

    if (dist / 'sitemap.xml').is_file():
        (dist / 'sitemap.xml').write_text(sitemap, encoding='utf-8')

    print(f'PASS: generated {generated_count} clean EN/ZH/TH capabilities landing pages (0 unapproved cases exposed)')


if __name__ == '__main__':
    generate()
