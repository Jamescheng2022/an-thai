"""Compile four specialised service hubs into the existing locale shells.

Only the public reviewed manifest enters dist. Existing navigation, contact
form, corporate credentials, analytics and canonical routes are preserved.
"""
from pathlib import Path
from html import escape as esc
from urllib.parse import quote, urljoin
import json
import re

ROOT=Path(__file__).resolve().parent.parent
DIST=ROOT/'dist'
BASE='https://an-thai.com'
DATA=json.loads((ROOT/'content/expanded-services.json').read_text(encoding='utf-8'))
BY_SLUG={s['slug']:s for s in DATA}
LANGS={'en':'en','zh':'zh-CN','th':'th'}
UI={
 'en':dict(home='Home',services='Services',special='Specialised engineering services',applications='Applications and capabilities',scope='Engineering scope & requirements',deliverables='Typical deliverables',quote='Request a quotation',inputs='What to prepare for a quotation',faq='Frequently asked questions',references='Technical references',related='Related services',art='Reference photograph',contact='Contact AN-THAI',explore='Explore services',see='Learn more',region='THAILAND · ENGINEERING SERVICES',language='Language'),
 'zh':dict(home='首页',services='工程服务',special='专项工程与检测服务',applications='应用与服务范围',scope='工程与验收依据',deliverables='典型交付物',quote='获取项目报价',inputs='询价前准备的资料',faq='常见问题',references='技术规范与来源',related='相关服务',art='行业参考照片',contact='联系安泰',explore='查看服务',see='查看服务',region='泰国 · 工程检测与技术服务',language='语言'),
 'th':dict(home='หน้าแรก',services='บริการ',special='บริการวิศวกรรมเฉพาะทาง',applications='ประเภทงานและขอบเขตบริการ',scope='ข้อกำหนดด้านวิศวกรรม',deliverables='เอกสารและผลการดำเนินงาน',quote='ขอใบเสนอราคา',inputs='ข้อมูลสำหรับขอใบเสนอราคา',faq='คำถามที่พบบ่อย',references='มาตรฐานและแหล่งอ้างอิง',related='บริการที่เกี่ยวข้อง',art='ภาพถ่ายอ้างอิงอุตสาหกรรม',contact='ติดต่อ AN-THAI',explore='ดูบริการ',see='ดูรายละเอียด',region='ประเทศไทย · บริการวิศวกรรม',language='ภาษา')
}
def prefix(l): return '' if l=='en' else '/'+l
def route(l,slug): return prefix(l)+'/services/'+slug+'/'
# Photos are contextual, not evidence of own projects. Retain verified source credit.
PHOTOS={
 'piping':('/assets/images/research/ut-pipeline-weld.webp',1200,900,'Davidmack / Wikimedia Commons','https://commons.wikimedia.org/wiki/File:Ultrasonic_pipeline_test.jpg',{'en':'Ultrasonic inspection of a pipe weld','zh':'管道焊缝超声检测','th':'การตรวจสอบรอยเชื่อมท่อด้วยคลื่นอัลตราโซนิก'}),
 'solar':('/assets/images/engineering-services/solar-foundations-installed.webp',1280,720,'','',{'en':'Solar mounting structure on concrete pile foundations','zh':'混凝土桩基上的光伏组件支架','th':'โครงสร้างติดตั้งแผงโซลาร์เซลล์บนฐานรากเสาเข็มคอนกรีต'}),
 'steel':('/assets/images/steel/steel-welding.webp',900,506,'Cemrecan Yurtman / Unsplash','https://unsplash.com/photos/welder-working-on-a-piece-of-metal-in-a-factory-JpzMc-FMUes',{'en':'Steel welding in a fabrication workshop','zh':'钢结构加工车间焊接','th':'งานเชื่อมเหล็กในโรงงานผลิต'}),
 'factory':('/assets/images/steel/steel-hero-photo.webp',1440,960,'Declan Sun / Unsplash','https://unsplash.com/photos/industrial-interior-with-metal-beams-and-an-overhead-crane-TJ8YzRIiNfg',{'en':'Existing industrial hall and crane girders','zh':'工业厂房及吊车梁','th':'โถงโรงงานและคานรองรับเครน'})
}
def image(s): return PHOTOS[s['icon']][0]
def photo(s,l,hero=False):
    path,w,h,author,source,alt=PHOTOS[s['icon']]
    return f'<img src="{path}" width="{w}" height="{h}" alt="{esc(alt[l],quote=True)}" decoding="async"'+(' fetchpriority="high"' if hero else ' loading="lazy"')+'>'
def photo_caption(s,l):
    path,w,h,author,source,alt=PHOTOS[s['icon']]
    if not source:
        historic={'en':'Historical field reference · not an AN-THAI project','zh':'历史工程现场参考 · 非安泰承建项目','th':'ภาพอ้างอิงจากโครงการในอดีต ไม่ใช่โครงการของ AN-THAI'}
        return f'{esc(alt[l])} · {esc(historic[l])}'
    return f'{esc(alt[l])} · {esc(UI[l]["art"])} · <a href="{esc(source,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(author)}</a>'
def extra_field_photo(s,l):
    if s['icon']!='solar': return ''
    caption={'en':'Precast concrete pile installation for solar foundations · historical field reference','zh':'光伏基础预制混凝土桩施工 · 历史现场参考','th':'งานติดตั้งเสาเข็มคอนกรีตสำเร็จรูปสำหรับฐานรากโซลาร์เซลล์ · ภาพอ้างอิงในอดีต'}[l]
    return f'<figure class="exp-field-photo"><img src="/assets/images/engineering-services/solar-pile-installation.webp" width="1280" height="950" alt="{esc(caption,quote=True)}" loading="eager" decoding="async"><figcaption class="exp-caption">{esc(caption)}</figcaption></figure>'
def contact(l,s): return prefix(l)+'/contact.html?route=testing&category='+quote(s['en']['short'],safe='')+'#enquiry-form'
def list_html(values): return '<ul class="exp-list">'+''.join('<li>'+esc(v)+'</li>' for v in values)+'</ul>'
def href_list(l,items):
    return '<div class="exp-linklist">'+''.join(f'<a href="{route(l,s["slug"])}">{esc(s[l]["short"])} <span aria-hidden="true">→</span></a>' for s in items)+'</div>'
def css(text):
    if '/assets/css/expanded-services.css' not in text:
        text=text.replace('</head>','<link rel="stylesheet" href="/assets/css/expanded-services.css" />\n</head>',1)
    return text
def write(p,content):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding='utf-8')
def shell(l):
    p=DIST / (prefix(l).lstrip('/')+'/services/index.html').lstrip('/')
    out=p.read_text(encoding='utf-8')
    # Existing locale shell may have document-relative footer links. Resolve
    # against its source document, never against the new deeper route.
    def abs_rel(m):
        q=m.group(1); val=m.group(2)
        return f'{q}="{urljoin(prefix(l)+"/services/index.html",val)}"'
    return re.sub(r'\b(href|src)="(\.{1,2}/[^"]+)"',abs_rel,out)
def render(l,s):
    u=UI[l];d=s[l];slug=s['slug'];url=BASE+route(l,slug)
    link=contact(l,s)
    cards=''.join(f'<article class="exp-card"><h3>{esc(h)}</h3><p>{esc(body)}</p></article>' for h,body in d['cards'])
    questions=''.join(f'<details class="acc-item"><summary>{esc(q)} <span aria-hidden="true" class="acc-icon">+</span></summary><div class="acc-panel">{esc(a)}</div></details>' for q,a in d['faq'])
    refs=''.join(f'<a href="{esc(href,quote=True)}" rel="noopener noreferrer" target="_blank">{esc(title)} →</a>' for title,href in s['references'])
    main=f'''<main id="main-content"><div class="container exp-service">
      <nav class="exp-crumb" aria-label="{esc(u['services'])}"><a href="{prefix(l)}/">{esc(u['home'])}</a><span aria-hidden="true">/</span><a href="{prefix(l)}/services/">{esc(u['services'])}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(d['short'])}</span></nav>
      <section class="exp-hero">
        <div><span class="tag-pill">{esc(u['region'])}</span><h1>{esc(d['title'])}</h1><p>{esc(d['intro'])}</p><a class="btn btn-accent" href="{esc(link,quote=True)}">{esc(u['quote'])} →</a></div>
        <figure class="exp-photo">{photo(s,l,True)}<figcaption class="exp-caption">{photo_caption(s,l)}</figcaption></figure>
      </section>
      <section class="exp-section"><h2 class="h2">{esc(u['applications'])}</h2><div class="exp-cards">{cards}</div>{extra_field_photo(s,l)}</section>
      <section class="exp-section"><h2 class="h2">{esc(u['scope'])}</h2><div class="exp-boundary">{esc(d['boundary'])}</div></section>
      <section class="exp-section grid-2"><div><h2 class="h2">{esc(u['deliverables'])}</h2>{list_html(d['deliverables'])}</div>
        <div class="exp-cta"><h2 class="h2">{esc(u['inputs'])}</h2>{list_html(d['inputs'])}<a class="btn btn-accent" href="{esc(link,quote=True)}">{esc(u['contact'])} →</a></div></section>
      <section class="exp-section"><h2 class="h2">{esc(u['faq'])}</h2><div class="accordion-group">{questions}</div></section>
      <section class="exp-section"><h2 class="h2">{esc(u['references'])}</h2><div class="exp-refs">{refs}</div></section>
      <section class="exp-section"><h2 class="h2">{esc(u['related'])}</h2>{href_list(l,[BY_SLUG[x] for x in s['related']])}</section>
    </div></main>'''
    out=shell(l)
    out=re.sub(r'<main\b.*?</main>',lambda _:main,out,count=1,flags=re.S)
    title=d['title']+' | AN-THAI Engineering'
    out=re.sub(r'<title>.*?</title>',lambda _:f'<title>{esc(title)}</title>',out,count=1,flags=re.S)
    out=re.sub(r'<link rel="(?:alternate|canonical)"[^>]*>\s*','',out)
    out=re.sub(r'<meta (?:name="(?:description|twitter:[^"]*)"|property="og:[^"]*")[^>]*>\s*','',out)
    out=re.sub(r'<script type="application/ld\+json">.*?</script>','',out,flags=re.S)
    alternates=''.join(f'<link rel="alternate" hreflang="{lc}" href="{BASE+route(k,slug)}" />' for k,lc in LANGS.items())
    alternates+=f'<link rel="alternate" hreflang="x-default" href="{BASE+route("en",slug)}" />'
    graph=[{'@type':'Organization','@id':BASE+'/#organization','name':'AN-THAI Engineering Company Limited','url':BASE+'/'},
           {'@type':'Service','@id':url+'#service','name':d['title'],'description':d['intro'],'provider':{'@id':BASE+'/#organization'},'areaServed':{'@type':'Country','name':'Thailand'},'url':url,'inLanguage':LANGS[l]},
           {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':name,'item':href} for i,(name,href) in enumerate([(u['home'],BASE+prefix(l)+'/'),(u['services'],BASE+prefix(l)+'/services/'),(d['short'],url)])]}]
    meta=f'<link rel="canonical" href="{url}" />{alternates}<meta name="description" content="{esc(d["intro"],quote=True)}"><meta property="og:site_name" content="AN-THAI Engineering"><meta property="og:title" content="{esc(title,quote=True)}"><meta property="og:description" content="{esc(d["intro"],quote=True)}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE+image(s)}"><meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')+'</script>'
    out=out.replace('</head>',meta+'</head>',1)
    nav='<nav class="lang-switch" aria-label="'+esc(u['language'],quote=True)+'">'+''.join(f'<a href="{route(k,slug)}" class="lang-btn" data-language="{k}" data-lang="{k.upper()}" lang="{lc}" hreflang="{lc}" aria-pressed="{str(k==l).lower()}"'+(' aria-current="true"' if k==l else '')+'>'+{'en':'EN','zh':'中文','th':'ไทย'}[k]+'</a>' for k,lc in LANGS.items())+'</nav>'
    out=re.sub(r'<nav class="lang-switch"[^>]*>.*?</nav>',lambda _:nav,out,flags=re.S)
    return css(out)
def add_crosslinks(l):
    folder=DIST/prefix(l).lstrip('/')
    u=UI[l];p=folder/'services/index.html'
    cards=''.join(f'<article class="d2-hub-card"><a class="d2-hub-media" href="{route(l,s["slug"])}">{photo(s,l)}</a><div class="d2-hub-body"><a class="d2-hub-head" href="{route(l,s["slug"])}"><span class="d2-hub-name">{esc(s[l]["short"])}</span><span aria-hidden="true">→</span></a><span class="exp-hub-photo-note">{esc(u["art"])}</span></div></article>' for s in DATA)
    block=f'<section class="exp-hub" id="specialized-services"><div class="container"><h2 class="h2">{esc(u["special"])}</h2><div class="d2-hub-grid">{cards}</div></div></section>'
    write(p,css(p.read_text(encoding='utf-8').replace('</main>',block+'</main>',1)))
    # Retain the existing five navigation destinations and add concise, discoverable in-page links.
    for fname,slugs in [('index.html',[]),('testing.html',list(BY_SLUG)),('data-centers.html',['piping-weld-ndt','steel-weld-ndt']),('steel-procurement.html',['steel-weld-ndt'])]:
        f=folder/fname;out=f.read_text(encoding='utf-8')
        links=href_list(l,[BY_SLUG[x] for x in slugs]) if slugs else f'<div class="exp-linklist"><a href="{prefix(l)}/services/#specialized-services">{esc(u["explore"])} <span aria-hidden="true">→</span></a></div>'
        section=f'<section class="section exp-inline" id="specialized-services-entry"><div class="container"><h2 class="h2">{esc(u["special"])}</h2>{links}</div></section>'
        if fname=='index.html':
            # Right after established home service matrix, ahead of Insights.
            marker='<section class="section home-insights-section">'
            if marker not in out: raise ValueError(f'Missing home insertion marker {l}')
            out=out.replace(marker,section+marker,1)
        else:
            # Following hero, before general capabilities so prospective buyers can find it quickly.
            pos=out.index('</section>',out.index('<main'))+len('</section>')
            out=out[:pos]+section+out[pos:]
        write(f,css(out))
def main():
    assert len(BY_SLUG)==4
    for s in DATA:
        assert re.fullmatch('[a-z0-9-]+',s['slug']) and (ROOT/image(s).lstrip('/')).is_file()
        for l in LANGS:
            assert all(k in s[l] for k in ['short','title','intro','cards','boundary','deliverables','inputs','faq'])
    # Render detail pages from unmodified hub shells before inserting crosslinks.
    for l in LANGS:
        for s in DATA:
            p=DIST/route(l,s['slug']).lstrip('/')/'index.html'
            write(p,render(l,s))
        add_crosslinks(l)
    llms=DIST/'llms.txt'
    text=llms.read_text(encoding='utf-8')
    text+='\n## Specialised engineering services in Thailand\n'
    for s in DATA: text+=f'- [{s["en"]["short"]}]({BASE+route("en",s["slug"])})\n'
    write(llms,text)
    print('PASS: compiled 4 specialised services × 3 languages; existing navigation and contact form retained')
if __name__=='__main__':
    main()
