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
            ('/testing.html', '/assets/images/hero-field-clean.webp', 530, 318, '01 · Testing & Engineering Services', 'Foundation testing, geotechnical investigation, structural and material inspection, monitoring, design adaptation and owner-side quality assurance.', 'Explore Testing Services →', ''),
            ('/steel-procurement.html', '/assets/images/steel/steel-fabrication.webp', 800, 1000, '02 · Steel Structures & Procurement', 'Direct structural steel supply and independent procurement, including detailing, fabrication coordination, inspection, traceability and international delivery.', 'Explore Steel Solutions →', ''),
            ('/cement-mining-equipment.html', '/assets/images/v14/cement-grinding-mill-hall.webp', 636, 477, '03 · Cement & Mining Engineering', 'Equipment, complete production systems, EP/EPC delivery, installation, commissioning, modernization and process optimization.', 'Explore Industrial Projects →', ''),
            ('/testing-instruments.html', '/assets/images/v14/instrument-pda-analyzer.webp', 1200, 668, '04 · Testing & Measurement Equipment', 'Professional testing instruments, measurement systems, monitoring equipment and technical support.', 'Explore Equipment →', ''),
        ],
        'taxLabel': 'Evidence Governance',
        'taxHeading': 'Verified Case & Reference Taxonomy',
        'taxLead': 'To protect client confidentiality and uphold factual accuracy, every project reference falls into one of three distinct attribution tiers.',
        'tax1Tag': 'TIER 01 · AN-THAI DIRECT',
        'tax1Title': 'AN-THAI Direct Contract Deliverables (NDA Protected)',
        'tax1Body': 'Commercial testing reports and client structural packages executed by AN-THAI Engineering Co., Ltd. remain subject to bilateral NDA confidentiality. Sanitized governance architecture and bilingual report structure are available during scope discussions.',
        'tax1LinkLabel': 'Inspect Sanitized QA & Report Architecture →',
        'tax1LinkHref': '/testing.html#testing-report-examples',
        'tax1CtaLabel': 'Request Testing Scope Review',
        'tax1CtaHref': '/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form',
        'tax1Steps': [
            '01 · Raw Logs & Calibration: pile ID, rig/jack calibration ID, time-stamped curves/waveforms and site records.',
            '02 · AN-THAI Verification: method compliance review, CAPWAP/PIT/CSL screening and revision R0 lock.',
            '03 · COE 3201/68 Sign-Off: explicit scope and limitations, licensed Thai PE review and Or.1 readiness.',
            '04 · Controlled Report: ATE-RPT-SLT/PDA/PIT/CSL/PLT bilingual deliverables (client data protected under NDA).',
        ],
        'tax2Tag': 'TIER 02 · PRIOR TEAM & PARTNER SCOPE',
        'tax2Title': 'Founding Team & Manufacturing Partner Domains (Anonymized)',
        'tax2Body': 'Representative technical experience spans Thailand deep-foundation proof loading, structural steel fabrication supervision (China and Vietnam mills), and industrial cement grinding & conveyor EP coordination — stated transparently as domain capability rather than rebadged client contracts.',
        'tax2SubA': 'Foundation QA & Static Settlement Observation',
        'tax2SubB': 'Modular Industrial Steel Conveyor Gallery Erection',
        'tax2LinkA': 'Explore Structural Steel Supply →',
        'tax2HrefA': '/steel-procurement.html',
        'tax2LinkB': 'Explore Cement & Mining Systems →',
        'tax2HrefB': '/cement-mining-equipment.html',
        'tax3Tag': 'TIER 03 · TECHNICAL REFERENCES',
        'tax3Title': 'Published Standards, Method Comparisons & RFQ Checklists',
        'tax3Body': 'Verified engineering checklists connecting ASTM, AWS, EN, and Thai EIT practice directly to client test-planning and procurement gates.',
        'tax3Links': [
            ('/insights/static-load-vs-pda-thailand-pile-capacity.html', 'Static Load vs. High-Strain Dynamic (PDA) in Thailand', '/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form', 'Inquire Testing →'),
            ('/insights/data-center-foundation-geotechnical-structural-steel-thailand-checklist.html', 'Data Center Soft-Clay Geotech, Steel & Permit Checklist', '/contact.html?type=data-center&ref=data-center#enquiry-form', 'Inquire Data Center →'),
            ('/insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html', 'Structural Steel RFQ, EN 10204 3.1 MTC & NDT Checklist', '/contact.html?route=02%20Steel%20Structures%20%26%20Procurement#enquiry-form', 'Inquire Steel →'),
            ('/insights/cement-mining-grinding-circuit-process-data-rfq-checklist.html', 'Cement & Mineral Grinding Process Data RFQ Checklist', '/contact.html?route=03%20Cement%20%26%20Mining%20Engineering#enquiry-form', 'Inquire Cement/Mining →'),
        ],
        'credTitle': 'Technical Documentation',
        'credBody': 'Project-specific method statements, technical documentation and scope information are available through direct discussion with the AN-THAI team.',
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
            ('/zh/testing.html', '/assets/images/hero-field-clean.webp', 530, 318, '01 · 检测与工程技术服务', '提供桩基检测、岩土勘察、结构与材料检测、工程监测、设计转化及业主方质量保障。', '了解检测服务 →', ''),
            ('/zh/steel-procurement.html', '/assets/images/steel/steel-fabrication.webp', 800, 1000, '02 · 钢结构与采购', '提供钢结构直接供货与独立采购，涵盖深化设计、制造协调、检验、追溯及国际交付。', '了解钢构方案 →', ''),
            ('/zh/cement-mining-equipment.html', '/assets/images/v14/cement-grinding-mill-hall.webp', 636, 477, '03 · 水泥与矿山工程', '提供设备、完整生产系统、EP/EPC 交付、安装、调试、现代化及工艺优化。', '了解工业项目 →', ''),
            ('/zh/testing-instruments.html', '/assets/images/v14/instrument-pda-analyzer.webp', 1200, 668, '04 · 检测与测量设备', '提供专业检测仪器、测量系统、监测设备与技术支持。', '了解设备 →', ''),
        ],
        'taxLabel': '证据与案例分级体系',
        'taxHeading': '经核验的三级案例与工程依据分类',
        'taxLead': '为严格遵守客户保密协议并保持技术事实透明，本站全部工程参考均按以下三个归属层级清晰区分，绝不混同主体。',
        'tax1Tag': '一级 · 安泰直接承接',
        'tax1Title': '安泰工程直接合同与报告治理（受保密协议保护）',
        'tax1Body': '由 AN-THAI Engineering Co., Ltd. 直接承接的客户商业检测与结构交付物受双方保密协议约束，不在公网公开客户名称与原始报告。项目洽谈期间可查阅脱敏版质量管理与报告签批架构。',
        'tax1LinkLabel': '查看脱敏报告质控与签批流程 →',
        'tax1LinkHref': '/zh/testing.html#testing-report-examples',
        'tax1CtaLabel': '发起检测范围沟通',
        'tax1CtaHref': '/zh/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form',
        'tax1Steps': [
            '01 · 原始记录与标定：桩号、设备与千斤顶标定证书号、时间戳曲线/波形及现场传感器照片。',
            '02 · 安泰技术复核：方法规范合规核查、CAPWAP/PIT/CSL 边界异常排查及 R0 版本锁定。',
            '03 · 泰国资质签批 (COE 3201/68)：明确标注试验范围与局限声明、泰国 PE 签批及 Or.1 申报就绪。',
            '04 · 受控交付报告：ATE-RPT-SLT/PDA/PIT/CSL/PLT 中英双语报告模板（客户资料受 NDA 保护）。',
        ],
        'tax2Tag': '二级 · 团队过往及合作工厂能力',
        'tax2Title': '核心工程团队过往领域与制造协同范围（脱敏摘要）',
        'tax2Body': '团队核心经验及合作伙伴体系覆盖泰国深基础承载力验证、中国/越南钢结构加工监造与 MTC 追溯、以及水泥粉磨与矿山输送 EP 集成协调，均严格作为专业能力背景说明，不转冠名安泰直接客户合同。',
        'tax2SubA': '桩基静载试验与水准沉降观测实景',
        'tax2SubB': '工业矿山模块化钢结构输送廊道吊装',
        'tax2LinkA': '了解钢结构供货与监造 →',
        'tax2HrefA': '/zh/steel-procurement.html',
        'tax2LinkB': '了解水泥与矿山工程系统 →',
        'tax2HrefB': '/zh/cement-mining-equipment.html',
        'tax3Tag': '三级 · 第三方标准与方法参考',
        'tax3Title': '现行技术规范、方法对比与买家询价核查表',
        'tax3Body': '汇编 ASTM、AWS、EN 与泰国 EIT 实践对应的现场核查文章与技术参考，直连对应专业询盘通道。',
        'tax3Links': [
            ('/insights/static-load-vs-pda-thailand-pile-capacity.html', '泰国工程桩基静载与高应变 PDA 方法对比', '/zh/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form', '咨询检测方案 →'),
            ('/insights/data-center-foundation-geotechnical-structural-steel-thailand-checklist.html', '泰国数据中心软土桩基、钢构与合规核查表', '/zh/contact.html?type=data-center&ref=data-center#enquiry-form', '咨询数据中心 →'),
            ('/insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html', '钢结构出口采购 EN 10204 3.1 与 NDT 核查表', '/zh/contact.html?route=02%20Steel%20Structures%20%26%20Procurement#enquiry-form', '咨询钢结构 →'),
            ('/insights/cement-mining-grinding-circuit-process-data-rfq-checklist.html', '水泥与矿山粉磨系统工艺参数 RFQ 核查表', '/zh/contact.html?route=03%20Cement%20%26%20Mining%20Engineering#enquiry-form', '咨询水泥矿山 →'),
        ],
        'credTitle': '技术文件',
        'credBody': '项目专用的方法说明、技术文件及范围资料可通过与安泰团队直接沟通获取。',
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
            ('/th/testing.html', '/assets/images/hero-field-clean.webp', 530, 318, '01 · บริการทดสอบและวิศวกรรม', 'ทดสอบฐานราก สำรวจปฐพี ตรวจสอบโครงสร้างและวัสดุ ติดตามงานวิศวกรรม ปรับแบบ และ QA ฝ่ายเจ้าของโครงการ', 'ดูบริการทดสอบ →', ''),
            ('/th/steel-procurement.html', '/assets/images/steel/steel-fabrication.webp', 800, 1000, '02 · โครงสร้างเหล็กและการจัดหา', 'จัดหาโครงสร้างเหล็กโดยตรงและบริการจัดหาอิสระ รวม detailing ประสานการผลิต ตรวจสอบ การตรวจสอบย้อนกลับ และการส่งมอบระหว่างประเทศ', 'ดูโซลูชันโครงสร้างเหล็ก →', ''),
            ('/th/cement-mining-equipment.html', '/assets/images/v14/cement-grinding-mill-hall.webp', 636, 477, '03 · วิศวกรรมปูนซีเมนต์และเหมืองแร่', 'อุปกรณ์ ระบบการผลิตครบชุด การส่งมอบ EP/EPC การติดตั้ง ทดสอบระบบ ปรับปรุงโรงงาน และเพิ่มประสิทธิภาพกระบวนการ', 'ดูโครงการอุตสาหกรรม →', ''),
            ('/th/testing-instruments.html', '/assets/images/v14/instrument-pda-analyzer.webp', 1200, 668, '04 · เครื่องมือทดสอบและวัด', 'เครื่องมือทดสอบ ระบบวัด อุปกรณ์ติดตาม และการสนับสนุนทางเทคนิคสำหรับงานวิศวกรรม', 'ดูอุปกรณ์ →', ''),
        ],
        'taxLabel': 'หลักธรรมาภิบาลข้อมูลผลงาน',
        'taxHeading': 'การจำแนกประเภทผลงานและข้อมูลอ้างอิงที่ตรวจสอบแล้ว',
        'taxLead': 'เพื่อรักษาความลับตามสัญญาของลูกค้าและความถูกต้องของแหล่งที่มา ข้อมูลอ้างอิงทั้งหมดถูกแยกเป็น 3 ระดับอย่างชัดเจน',
        'tax1Tag': 'ระดับ 01 · โครงการโดยตรงของ AN-THAI',
        'tax1Title': 'ระบบกำกับคุณภาพและรายงานทดสอบมาตรฐาน (คุ้มครองภายใต้ NDA)',
        'tax1Body': 'รายงานผลการทดสอบและเอกสารโครงการจริงของลูกค้าอยู่ภายใต้ข้อตกลงการรักษาความลับ (NDA) จึงไม่เปิดเผยชื่อผู้ว่าจ้างหรือรายงานดิบบนเว็บไซต์สาธารณะ แต่สามารถขอดูโครงสร้างแบบฟอร์มควบคุมคุณภาพและผังการลงนามโดยวิศวกรไทยได้',
        'tax1LinkLabel': 'ดูโครงสร้างระบบ QA และผังรายงานมาตรฐาน →',
        'tax1LinkHref': '/th/testing.html#testing-report-examples',
        'tax1CtaLabel': 'ปรึกษาขอบเขตงานทดสอบ',
        'tax1CtaHref': '/th/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form',
        'tax1Steps': [
            '01 · บันทึกภาคสนามและการสอบเทียบ: รหัสเสาเข็ม ใบสอบเทียบแม่แรง/หัววัด บันทึกเวลาจริง และภาพหน้างาน',
            '02 · การทวนสอบโดย AN-THAI: ตรวจความถูกต้องตามมาตรฐาน คัดกรองสัญญาณ CAPWAP/PIT/CSL และล็อกฉบับ R0',
            '03 · การลงนามตามกรอบ COE 3201/68: ระบุขอบเขตและข้อจำกัดชัดเจน ลงนามโดยวิศวกรไทยพร้อมยื่น อ.1',
            '04 · รายงานมาตรฐานควบคุม: ชุดรายงานสองภาษา ATE-RPT-SLT/PDA/PIT/CSL/PLT (คุ้มครองภายใต้ NDA)',
        ],
        'tax2Tag': 'ระดับ 02 · ประสบการณ์ทีมงานและโรงงานพันธมิตร',
        'tax2Title': 'ขอบเขตความเชี่ยวชาญเดิมของทีมวิศวกรและพันธมิตรผู้ผลิต (ไม่ระบุชื่อโครงการ)',
        'tax2Body': 'ครอบคลุมประสบการณ์ด้านการทดสอบฐานรากในประเทศไทย การกำกับงานผลิตโครงสร้างเหล็กและการตรวจสอบใบรับรองวัสดุในจีนและเวียดนาม รวมถึงระบบบดปูนซีเมนต์และสายพานลำเลียงอุตสาหกรรม โดยระบุตามขอบเขตเทคนิคจริง',
        'tax2SubA': 'การทดสอบรับน้ำหนักแบบสถิตและการสังเกตการทรุดตัว',
        'tax2SubB': 'การยกติดตั้งโครงสร้างเหล็กสะพานสายพานลำเลียงโมดูลาร์',
        'tax2LinkA': 'ดูบริการโครงสร้างเหล็ก →',
        'tax2HrefA': '/th/steel-procurement.html',
        'tax2LinkB': 'ดูระบบปูนซีเมนต์และเหมืองแร่ →',
        'tax2HrefB': '/th/cement-mining-equipment.html',
        'tax3Tag': 'ระดับ 03 · เอกสารมาตรฐานและแนวทางทางเทคนิค',
        'tax3Title': 'บทความเปรียบเทียบวิธีทดสอบและรายการตรวจสอบการจัดซื้อ',
        'tax3Body': 'เชื่อมโยงมาตรฐาน ASTM, AWS, EN และ วสท. เข้ากับการวางแผนทดสอบและจัดซื้อจริง พร้อมช่องทางติดต่อสายงานเฉพาะทาง',
        'tax3Links': [
            ('/insights/static-load-vs-pda-thailand-pile-capacity.html', 'เปรียบเทียบ Static Load Test กับ PDA สำหรับฐานรากในไทย', '/th/contact.html?route=01%20Testing%20%26%20Engineering%20Services#enquiry-form', 'สอบถามงานทดสอบ →'),
            ('/insights/data-center-foundation-geotechnical-structural-steel-thailand-checklist.html', 'รายการตรวจงานฐานราก โครงสร้างเหล็ก และใบอนุญาตดาต้าเซ็นเตอร์', '/th/contact.html?type=data-center&ref=data-center#enquiry-form', 'สอบถามดาต้าเซ็นเตอร์ →'),
            ('/insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html', 'แนวทางตรวจใบรับรองวัสดุ EN 10204 3.1 และ NDT โครงสร้างเหล็ก', '/th/contact.html?route=02%20Steel%20Structures%20%26%20Procurement#enquiry-form', 'สอบถามโครงสร้างเหล็ก →'),
            ('/insights/cement-mining-grinding-circuit-process-data-rfq-checklist.html', 'ข้อมูลกระบวนการที่จำเป็นสำหรับ RFQ ระบบบดปูนซีเมนต์และแร่', '/th/contact.html?route=03%20Cement%20%26%20Mining%20Engineering#enquiry-form', 'สอบถามปูนซีเมนต์และแร่ →'),
        ],
        'credTitle': 'เอกสารทางเทคนิค',
        'credBody': 'เอกสารวิธีทำงาน ข้อมูลทางเทคนิค และขอบเขตเฉพาะโครงการสามารถหารือโดยตรงกับทีม AN-THAI',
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
  <link rel="stylesheet" href="/assets/vendor/bootstrap-5.3.9/bootstrap.min.css" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  <link rel="stylesheet" href="/assets/css/anthai-v13.css" />
  <script type="application/ld+json">{schemas_json}</script>
</head>
<body>
  <a href="#main-content" class="skip-link at-skip">Skip to main content</a>
  <header class="site-header at-header">
    <div class="at-wrap at-header__inner">
      <a href="{prefix}/index.html" data-page-id="home" class="at-brand">
        <span class="at-brand__mark"><img src="/assets/images/brand-logo.webp" alt="AN-THAI" width="34" height="34" decoding="async" /></span>
        <span>
          <span class="at-brand__name">AN-THAI<span class="at-brand__ext"> ENGINEERING</span></span>
          <span class="at-brand__sub" data-i18n="brandSub">{tr("brandSub", "THAILAND · SUBSTRUCTURE TO SUPERSTRUCTURE")}</span>
        </span>
      </a>

      <nav class="at-nav" aria-label="Main navigation">
        <div class="at-dropdown-wrap" data-services-dropdown>
          <button type="button" class="at-nav__trigger" id="desktopServicesBtn" aria-expanded="false" aria-controls="desktopServicesMenu" aria-haspopup="true">
            <span data-i18n="navServices">{tr("navServices", "Services")}</span>
          </button>
          <div id="desktopServicesMenu" class="at-dropdown-menu" hidden role="menu">
            <a href="{prefix}/testing.html" role="menuitem" data-page-id="testing"><span data-i18n="svcMenu1">{tr("svcMenu1", "Testing & Engineering Services")}</span><span class="nav-drop-sub">/testing.html</span></a>
            <a href="{prefix}/steel-procurement.html" role="menuitem" data-page-id="steel"><span data-i18n="svcMenu2">{tr("svcMenu2", "Steel Structures & Procurement")}</span><span class="nav-drop-sub">/steel-procurement.html</span></a>
            <a href="{prefix}/cement-mining-equipment.html" role="menuitem" data-page-id="powder"><span data-i18n="svcMenu3">{tr("svcMenu3", "Cement & Mining Engineering")}</span><span class="nav-drop-sub">/cement-mining-equipment.html</span></a>
            <a href="{prefix}/testing-instruments.html" role="menuitem" data-page-id="instruments"><span data-i18n="svcMenu4">{tr("svcMenu4", "Testing & Measurement Equipment")}</span><span class="nav-drop-sub">/testing-instruments.html</span></a>
            <a href="{prefix}/data-centers.html" role="menuitem" data-page-id="data-centers"><span data-i18n="svcMenu5">{tr("svcMenu5", "Data Center Infrastructure")}</span><span class="nav-drop-sub">/data-centers.html</span></a>
          </div>
        </div>
        <a href="{prefix}/data-centers.html" class="at-nav__link" data-page-id="data-centers" data-i18n="navDataCenters">{tr("navDataCenters", "Data centers")}</a>
        <a href="{prefix}/insights/index.html" class="at-nav__link" data-page-id="insights" data-i18n="navInsights">{tr("navInsights", "Insights")}</a>
        <a href="{prefix}/about.html" class="at-nav__link" data-page-id="about" data-i18n="navAbout">{tr("navAbout", "About")}</a>
        <a href="{prefix}/contact.html" class="at-nav__link" data-page-id="contact" data-i18n="navContact">{tr("navContact", "Contact")}</a>
      </nav>

      <div class="at-header__right">
        <nav class="lang-switch" aria-label="{lang_label}">{lang_btns}</nav>
        <a class="header-contact at-nav-cta" href="{prefix}/contact.html#enquiry-form" data-i18n="navContactCta">{tr("navContactCta", "Contact us")}</a>
        <button id="mobileMenuBtn" type="button" class="at-menu-btn menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="mobileNav"><svg width="20" height="20" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M2.5 12a.5.5 0 0 1 .5-.5h10a.5.5 0 0 1 0 1H3a.5.5 0 0 1-.5-.5m0-4a.5.5 0 0 1 .5-.5h10a.5.5 0 0 1 0 1H3a.5.5 0 0 1-.5-.5m0-4a.5.5 0 0 1 .5-.5h10a.5.5 0 0 1 0 1H3a.5.5 0 0 1-.5-.5"/></svg></button>
      </div>
    </div>

    <nav id="mobileNav" class="at-mobile-nav mobile-nav" aria-label="Mobile navigation">
      <a href="{prefix}/index.html" class="at-mobile-nav__link" data-page-id="home" data-i18n="navHome">{tr("navHome", "Home")}</a>
      <button type="button" id="mobileServicesBtn" class="at-mobile-nav__link" aria-expanded="false" aria-controls="mobileServicesPanel">
        <span data-i18n="navServices">{tr("navServices", "Services")}</span>
      </button>
      <div id="mobileServicesPanel" class="at-mobile-sub" hidden>
        <a href="{prefix}/testing.html" data-page-id="testing" data-i18n="svcMenu1">{tr("svcMenu1", "Testing & Engineering Services")}</a>
        <a href="{prefix}/steel-procurement.html" data-page-id="steel" data-i18n="svcMenu2">{tr("svcMenu2", "Steel Structures & Procurement")}</a>
        <a href="{prefix}/cement-mining-equipment.html" data-page-id="powder" data-i18n="svcMenu3">{tr("svcMenu3", "Cement & Mining Engineering")}</a>
        <a href="{prefix}/testing-instruments.html" data-page-id="instruments" data-i18n="svcMenu4">{tr("svcMenu4", "Testing & Measurement Equipment")}</a>
        <a href="{prefix}/data-centers.html" data-page-id="data-centers" data-i18n="svcMenu5">{tr("svcMenu5", "Data Center Infrastructure")}</a>
      </div>
      <a href="{prefix}/data-centers.html" class="at-mobile-nav__link" data-page-id="data-centers" data-i18n="navDataCenters">{tr("navDataCenters", "Data centers")}</a>
      <a href="{prefix}/insights/index.html" class="at-mobile-nav__link" data-page-id="insights" data-i18n="navInsights">{tr("navInsights", "Insights")}</a>
      <a href="{prefix}/about.html" class="at-mobile-nav__link" data-page-id="about" data-i18n="navAbout">{tr("navAbout", "About")}</a>
      <a href="{prefix}/contact.html" class="at-mobile-nav__link" data-page-id="contact" data-i18n="navContact">{tr("navContact", "Contact")}</a>
    </nav>
  </header>

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer at-footer">
    <div class="at-wrap">
      <div class="at-footer__grid">
        <div>
          <p class="at-footer__head">AN-THAI ENGINEERING COMPANY LIMITED</p>
          <p style="margin:0 0 12px;color:#cbd5e1;" data-i18n="footerBusinessSummary">{tr("footerBusinessSummary", "Engineering services, structural steel, industrial equipment and engineering project delivery.")}</p>
          <p style="margin:0;color:#94a3b8;font-size:13px;" data-i18n="footerOfficeAddr">{tr("footerOfficeAddr", "1339 Arwan Building, Pracharat 1 Rd, Wongsawang, Bangsue District, Bangkok 10800, Thailand")}</p>
        </div>
        <div>
          <p class="at-footer__head" data-i18n="footerColServices">{tr("footerColServices", "Services")}</p>
          <ul>
            <li><a href="{prefix}/testing.html" data-i18n="svcMenu1">{tr("svcMenu1", "Testing & Engineering Services")}</a></li>
            <li><a href="{prefix}/steel-procurement.html" data-i18n="svcMenu2">{tr("svcMenu2", "Steel Structures & Procurement")}</a></li>
            <li><a href="{prefix}/cement-mining-equipment.html" data-i18n="svcMenu3">{tr("svcMenu3", "Cement & Mining Engineering")}</a></li>
            <li><a href="{prefix}/testing-instruments.html" data-i18n="svcMenu4">{tr("svcMenu4", "Testing & Measurement Equipment")}</a></li>
            <li><a href="{prefix}/data-centers.html" data-i18n="svcMenu5">{tr("svcMenu5", "Data Center Infrastructure")}</a></li>
          </ul>
        </div>
        <div>
          <p class="at-footer__head" data-i18n="footerColResources">{tr("footerColResources", "Resources")}</p>
          <ul>
            <li><a href="{prefix}/insights/index.html" data-i18n="navInsights">{tr("navInsights", "Insights")}</a></li>
            <li><a href="{prefix}/updates/index.html" data-i18n="navUpdates">{tr("navUpdates", "Verified updates")}</a></li>
            <li><a href="{prefix}/brochures.html" data-i18n="navBrochures">{tr("navBrochures", "Brochures")}</a></li>
            <li><a href="{prefix}/about.html" data-i18n="navAbout">{tr("navAbout", "About")}</a></li>
          </ul>
        </div>
        <div>
          <p class="at-footer__head" data-i18n="footerColContact">{tr("footerColContact", "Direct contact")}</p>
          <ul>
            <li><a href="tel:+66902921749">+66 90 292 1749</a></li>
            <li><a href="mailto:info@an-thai.com">info@an-thai.com</a></li>
            <li><a href="https://wa.me/66902921749" target="_blank" rel="noopener noreferrer">WhatsApp</a></li>
            <li><a href="https://line.me/ti/p/p0_XsfILmH" target="_blank" rel="noopener noreferrer nofollow">LINE</a></li>
            <li><a href="{prefix}/contact.html#direct-qr" data-i18n="navWeChatQr">{tr("navWeChatQr", "WeChat")}</a></li>
          </ul>
        </div>
      </div>
      <div class="at-footer__legal">
        <span data-i18n="footerCopy">{tr("footerCopy", "© 2026 AN-THAI Engineering Company Limited")}</span>
        <span style="display:flex;flex-wrap:wrap;gap:12px;">
          <a href="{prefix}/about.html#credentials" data-i18n="footerCredLink">{tr("footerCredLink", "COE 3201/68 · DBD 0105568029775")}</a>
          <a href="https://coe.or.th/" target="_blank" rel="noopener noreferrer" data-i18n="footerCoeLink">{tr("footerCoeLink", "COE Portal")}</a>
          <a href="https://datawarehouse2.dbd.go.th/" target="_blank" rel="noopener noreferrer" data-i18n="footerDbdLink">{tr("footerDbdLink", "DBD Portal")}</a>
        </span>
      </div>
    </div>
  </footer>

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
        '<div class="col-md-6">'
        '<a href="{href}" class="at-tile">'
        f'<div class="at-tile__media{" at-tile__media--contain" if "instrument-" in img else ""}"><img src="{img}" alt="{e(title)}" width="{w}" height="{h}" loading="lazy" /></div>'
        f'<h3 class="at-tile__title">{e(title)}</h3>'
        f'<p class="at-tile__desc">{e(summary)}</p>'
        f'<span class="at-tile__more">{e(cta)}</span>'
        '</a></div>'.replace('{href}', href)
        for href, img, w, h, title, summary, cta, note in ui['disciplines']
    )

    tax3_cards = ''.join(
        f'<div class="at-step">'
        f'<h3 class="at-step__title" style="font-size:17px;">{e(title)}</h3>'
        f'<div style="display:flex;flex-wrap:wrap;gap:12px 18px;margin-top:10px;">'
        f'<a href="{href}" class="at-tile__more" style="margin-top:0;">{e(ui["viewDetail"])}</a>'
        f'<a href="{inq_href}" class="at-textlink" style="font-size:13px;min-height:32px;">{e(inq_label)}</a>'
        f'</div></div>'
        for href, title, inq_href, inq_label in ui['tax3Links']
    )

    return f'''<section class="at-hero-stack" style="padding-bottom:44px;">
      <div class="at-wrap">
        <span class="at-label">{e(ui["eyebrow"])}</span>
        <h1 class="at-h1">{e(ui["h1"])}</h1>
        <p class="at-lead" style="margin-bottom:0;">{e(ui["lead"])}</p>
      </div>
    </section>

    <section class="at-sec">
      <div class="at-wrap">
        <div class="at-head"><h2 class="at-h2">{e(ui["disciplinesTitle"])}</h2></div>
        <div class="row g-4">{cards}</div>
      </div>
    </section>

    <section id="case-taxonomy" class="at-sec at-sec--bone">
      <div class="at-wrap">
        <div class="at-head">
          <div class="at-head__copy">
            <span class="at-label">{e(ui["taxLabel"])}</span>
            <h2 class="at-h2">{e(ui["taxHeading"])}</h2>
            <p class="at-p" style="margin-bottom:0;">{e(ui["taxLead"])}</p>
          </div>
        </div>

        <article class="at-split" style="padding-top:16px;">
          <div class="at-split__grid">
            <div class="at-split__media">
              <div class="at-diagram-frame">
                <img src="/assets/images/v14/diagrams/sanitized-testing-report-chain.svg" alt="{e(ui["tax1Title"])}" aria-describedby="caseDiagramSteps" width="1120" height="420" loading="lazy" />
              </div>
              <ol id="caseDiagramSteps" class="at-diagram-steps" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr));">
                {''.join(f'<li>{e(s)}</li>' for s in ui["tax1Steps"])}
              </ol>
            </div>
            <div class="at-split__copy">
              <span class="at-label">{e(ui["tax1Tag"])}</span>
              <h3 class="at-h2">{e(ui["tax1Title"])}</h3>
              <p class="at-p">{e(ui["tax1Body"])}</p>
              <div class="at-hero-actions">
                <a href="{e(ui["tax1CtaHref"])}" class="at-btn at-btn--sm">{e(ui["tax1CtaLabel"])}</a>
                <a href="{e(ui["tax1LinkHref"])}" class="at-textlink">{e(ui["tax1LinkLabel"])}</a>
              </div>
            </div>
          </div>
        </article>

        <article class="at-split at-split--flip">
          <div class="at-split__grid">
            <div class="at-split__media">
              <div class="row g-3">
                <div class="col-sm-6">
                  <div class="at-tile__media"><img src="/assets/images/v14/owner-kentledge-load-test.webp" alt="{e(ui["tax2SubA"])}" width="920" height="690" loading="lazy" /></div>
                  <p class="at-caption" style="margin-top:6px;">{e(ui["tax2SubA"])}</p>
                </div>
                <div class="col-sm-6">
                  <div class="at-tile__media"><img src="/assets/images/v14/conveyor-gallery-erection.webp" alt="{e(ui["tax2SubB"])}" width="784" height="923" loading="lazy" /></div>
                  <p class="at-caption" style="margin-top:6px;">{e(ui["tax2SubB"])}</p>
                </div>
              </div>
            </div>
            <div class="at-split__copy">
              <span class="at-label">{e(ui["tax2Tag"])}</span>
              <h3 class="at-h2">{e(ui["tax2Title"])}</h3>
              <p class="at-p">{e(ui["tax2Body"])}</p>
              <div style="display:flex;flex-wrap:wrap;gap:12px 24px;">
                <a href="{e(ui["tax2HrefA"])}" class="at-textlink">{e(ui["tax2LinkA"])}</a>
                <a href="{e(ui["tax2HrefB"])}" class="at-textlink">{e(ui["tax2LinkB"])}</a>
              </div>
            </div>
          </div>
        </article>

        <div style="padding-top:40px;">
          <span class="at-label">{e(ui["tax3Tag"])}</span>
          <h3 class="at-h2">{e(ui["tax3Title"])}</h3>
          <p class="at-p" style="margin-bottom:24px;">{e(ui["tax3Body"])}</p>
          <div class="at-steps" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr));">
            {tax3_cards}
          </div>
        </div>
      </div>
    </section>

    <section class="at-cta">
      <div class="at-wrap">
        <h2 class="at-h2">{e(ui["credTitle"])}</h2>
        <p class="at-lead">{e(ui["credBody"])}</p>
        <div class="at-hero-actions">
          <a href="{prefix}/contact.html" class="at-btn at-btn--light">{e(ui["credBtn"])}</a>
          <a href="https://wa.me/66902921749" target="_blank" rel="noopener noreferrer" class="at-btn at-btn--ghost-light">{e(ui["credWa"])}</a>
          <a href="{prefix}/contact.html#direct-qr" class="at-btn at-btn--ghost-light">{e(ui["credWeChat"])}</a>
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
