/**
 * Company posts on this website.
 *   GET /api/updates?limit=&before=        the list, for the blocks on the home, updates and feed pages
 *   GET /updates/p/<id> (and /zh/, /th/)   one post as a full page in this site's own frame
 *   GET /updates/posts.xml                 sitemap of the posts
 * Kept at the edge for one minute and never served older than that, so an edit or a withdrawal in SR Chat shows here
 * within about two minutes. If SR Chat is down the blocks stay hidden and the rest of the site is untouched.
 */
const { listPosts, onePost } = require('./_lib/company-posts.js');
const shell = require('./_lib/post-shell.json');

const SITE = 'https://an-thai.com';
const LANGS = { en: { prefix: '', tag: 'en', og: 'en_US' }, zh: { prefix: '/zh', tag: 'zh-CN', og: 'zh_CN' }, th: { prefix: '/th', tag: 'th', og: 'th_TH' } };
const W = {
  en: { home: 'Home', list: 'Updates', by: 'AN-THAI Engineering', edited: 'Edited', original: 'Original language', files: 'Files', ask: 'Ask about this', contact: 'Contact us', more: 'More updates', sample: 'Sample', goneTitle: 'This update was withdrawn', gone: 'The company has taken this update down.', missingTitle: 'Update not found', missing: 'This address does not lead to an update.', downTitle: 'This update is not available right now', down: 'Please try again in a few minutes.', back: 'See all updates', pages: 'pages' },
  zh: { home: '首页', list: '公司动态', by: '安泰工程', edited: '已编辑', original: '原文', files: '文件', ask: '就这条动态咨询', contact: '联系我们', more: '更多动态', sample: '示例', goneTitle: '这条动态已撤回', gone: '公司已经撤下这条动态。', missingTitle: '没有找到这条动态', missing: '这个地址下没有动态。', downTitle: '这条动态暂时打不开', down: '请过几分钟再试。', back: '查看全部动态', pages: '页' },
  th: { home: 'หน้าแรก', list: 'ข่าวสารบริษัท', by: 'AN-THAI วิศวกรรม', edited: 'แก้ไขแล้ว', original: 'ภาษาต้นฉบับ', files: 'ไฟล์', ask: 'สอบถามเรื่องนี้', contact: 'ติดต่อเรา', more: 'ข่าวสารอื่น', sample: 'ตัวอย่าง', goneTitle: 'ข่าวนี้ถูกถอนแล้ว', gone: 'บริษัทนำข่าวนี้ออกแล้ว', missingTitle: 'ไม่พบข่าวนี้', missing: 'ไม่มีข่าวที่ที่อยู่นี้', downTitle: 'เปิดข่าวนี้ไม่ได้ในขณะนี้', down: 'โปรดลองอีกครั้งในอีกไม่กี่นาที', back: 'ดูข่าวสารทั้งหมด', pages: 'หน้า' },
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const langOf = (s) => (/[\u0e00-\u0e7f]/.test(s) ? 'th' : /[\u3400-\u9fff]/.test(s) ? 'zh' : 'en');
const day = (iso) => new Date(Date.parse(iso) + 7 * 3600 * 1000).toISOString().slice(0, 10); // the company's own day, Bangkok
const clip = (s, n) => { const t = s.replace(/\s+/g, ' ').trim(); return [...t].length > n ? [...t].slice(0, n - 1).join('') + '…' : t; };

/** Plain text to paragraphs; web addresses become links, nothing else does. */
function paragraphs(s) {
  return s.split(/\n{2,}/).map((p) => p.trim()).filter(Boolean).map((p) => `<p>${p.split(/(https:\/\/[^\s<>"']+[^\s<>"'.,;:!?)，。；：！？）])/).map((x, i) => (i % 2 ? `<a href="${esc(x)}" target="_blank" rel="noopener noreferrer nofollow ugc">${esc(x.replace(/^https:\/\//, ''))}</a>` : esc(x).replace(/\n/g, '<br>'))).join('')}</p>`).join('\n');
}

function gallery(post) {
  const img = (m, first) => `<a class="cp-photo" href="${esc(m.full)}" target="_blank" rel="noopener"><img src="${esc(first ? m.full : m.small)}" alt="${esc(post.title)}"${m.width && m.height ? ` width="${m.width}" height="${m.height}"` : ''}${first ? ' fetchpriority="high"' : ' loading="lazy"'} decoding="async"></a>`;
  const shots = post.images.length ? `<div class="cp-gallery" data-count="${Math.min(post.images.length, 4)}">${post.images.map((m, i) => img(m, i === 0)).join('')}</div>` : '';
  const clips = post.videos.map((v) => `<video class="cp-video" controls playsinline preload="${v.poster ? 'none' : 'metadata'}"${v.poster ? ` poster="${esc(v.poster)}"` : ''} src="${esc(v.src)}"></video>`).join('');
  return shots + clips;
}

function page(lang, id, { head, main, status }) {
  const l = LANGS[lang], s = shell[lang];
  const own = (k) => `${LANGS[k].prefix}/updates/p/${id}`;
  const frame = s.html.replace(/(<a href=")[^"]*("[^>]*data-language="(en|zh|th)")/g, (_, a, b, k) => a + own(k) + b);
  const robots = status !== 200 || process.env.VERCEL_ENV !== 'production' ? '<meta name="robots" content="noindex, nofollow">' : '';
  // Same condition as scripts/inject-analytics.cjs, which writes this file and asks the visitor for consent.
  const ga = process.env.VERCEL_ENV === 'production' && /^G-(?!X+$)[A-Z0-9]+$/.test((process.env.NEXT_PUBLIC_GA_MEASUREMENT_ID || '').trim()) ? '\n<script id="ga4-loader" src="/assets/js/ga4.js" defer></script>' : '';
  return frame.replace('<!--POST_HEAD-->', () => `${head}\n${robots}${ga}`).replace('<!--POST_MAIN-->', () => `<main id="main-content" lang="${l.tag}">${main}</main>`);
}

function postPage(lang, post) {
  const w = W[lang], l = LANGS[lang], at = `${SITE}${l.prefix}/updates/p/${post.id}`, own = langOf(post.title + post.text);
  const about = clip(post.text || post.title, 155), image = post.images[0] ? new URL(post.images[0].full, SITE).href : `${SITE}/assets/images/hero-engineering-share.jpg`;
  const ld = { '@context': 'https://schema.org', '@type': 'BlogPosting', headline: clip(post.title, 110), datePublished: post.publishedAt, dateModified: post.editedAt || post.publishedAt, inLanguage: LANGS[own].tag, url: at, mainEntityOfPage: at, author: { '@type': 'Organization', name: 'AN-THAI Engineering Company Limited', url: SITE }, ...(post.images.length ? { image: post.images.map((m) => new URL(m.full, SITE).href) } : {}) };
  // One text in its own language behind three addresses: search engines get the one in that language.
  const main = `${SITE}${LANGS[own].prefix}/updates/p/${post.id}`;
  const head = `<title>${esc(clip(post.title, 70))} | ${esc(w.by)}</title>
<meta name="description" content="${esc(about)}">
<link rel="canonical" href="${main}">
<meta property="og:type" content="article"><meta property="og:site_name" content="AN-THAI Engineering"><meta property="og:title" content="${esc(clip(post.title, 110))}"><meta property="og:description" content="${esc(about)}"><meta property="og:url" content="${main}"><meta property="og:locale" content="${LANGS[own].og}"><meta property="og:image" content="${esc(image)}"><meta property="article:published_time" content="${post.publishedAt}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>`;
  const body = `<article class="container cp-post">
<nav aria-label="Breadcrumb" class="insight-breadcrumb"><a href="${l.prefix}/index.html">${w.home}</a> <span class="insight-breadcrumb__sep" aria-hidden="true">/</span> <a href="${l.prefix}/updates/index.html">${w.list}</a></nav>
<header class="cp-head"><h1 class="cp-title" lang="${LANGS[own].tag}">${esc(post.title)}</h1>
<div class="cp-meta"><span>${esc(w.by)}</span><time datetime="${post.publishedAt}">${day(post.publishedAt)}</time>${post.editedAt ? `<span>${w.edited} ${day(post.editedAt)}</span>` : ''}${own !== lang ? `<span class="cp-tag">${w.original}</span>` : ''}${post.sample ? `<span class="cp-tag cp-tag--sample">${w.sample}</span>` : ''}</div></header>
${gallery(post)}
${post.text ? `<div class="cp-text" lang="${LANGS[own].tag}">${paragraphs(post.text)}</div>` : ''}
${post.link ? `<p class="cp-link"><a href="${esc(post.link)}" target="_blank" rel="noopener noreferrer nofollow ugc">${esc(post.link.replace(/^https:\/\//, '').slice(0, 80))} ↗</a></p>` : ''}
${post.files.length ? `<div class="cp-files"><strong>${w.files}</strong>${post.files.map((f) => `<span>${esc(f.name)}${f.pages ? ` · ${f.pages} ${w.pages}` : ''}</span>`).join('')}</div>` : ''}
<div class="cp-cta"><a class="btn btn-accent" href="${l.prefix}/contact.html#enquiry-form" data-company-post-ask data-sr-chat-entry="post">${w.ask}</a></div>
</article>
<section class="section cp-more" data-company-posts="more" data-exclude="${post.id}" hidden><div class="container"><div class="cp-bar"><h2 class="h2">${w.more}</h2><a class="unit-link" href="${l.prefix}/updates/index.html">${w.back} →</a></div><div class="cp-grid"></div></div></section>`;
  return page(lang, post.id, { head, main: body, status: 200 });
}

function noticePage(lang, id, state, status) {
  const w = W[lang], l = LANGS[lang], k = state === 'withdrawn' ? 'gone' : state;
  return page(lang, id, { status, head: `<title>${esc(w[k + 'Title'])} | ${esc(w.by)}</title>`, main: `<section class="section cp-notice"><div class="container"><h1 class="h1">${esc(w[k + 'Title'])}</h1><p class="lead">${esc(w[k])}</p><p><a class="btn btn-accent" href="${l.prefix}/updates/index.html">${w.back}</a></p></div></section>` });
}

function send(res, status, type, body, edgeSeconds) {
  res.statusCode = status;
  res.setHeader('Content-Type', type);
  // The edge keeps it for a minute and then asks again before answering; browsers always ask the edge.
  res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
  res.setHeader('CDN-Cache-Control', edgeSeconds ? `public, s-maxage=${edgeSeconds}` : 'no-store');
  res.end(body);
}

module.exports = async function handler(req, res) {
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.setHeader('Allow', 'GET, HEAD'); return send(res, 405, 'application/json; charset=utf-8', '{"ok":false}', 0); }
  const q = new URL(req.url, SITE).searchParams;
  if (q.has('post')) {
    const lang = LANGS[q.get('lang')] ? q.get('lang') : 'en', id = String(q.get('post')).toLowerCase();
    const r = await onePost(id), safeId = /^[0-9a-f-]{36}$/.test(id) ? id : '';
    if (r.state === 'ok') return send(res, 200, 'text/html; charset=utf-8', postPage(lang, r.post), 60);
    const status = { withdrawn: 410, missing: 404, down: 503 }[r.state];
    if (status === 503) res.setHeader('Retry-After', '120');
    return send(res, status, 'text/html; charset=utf-8', noticePage(lang, safeId, r.state, status), status === 503 ? 0 : 30);
  }
  if (q.has('sitemap')) {
    const r = await listPosts({ limit: 50 });
    if (!r.ok) { res.setHeader('Retry-After', '600'); return send(res, 503, 'text/plain; charset=utf-8', 'unavailable', 0); }
    const urls = r.posts.filter((p) => !p.sample).map((p) => `<url><loc>${SITE}${LANGS[langOf(p.title + p.text)].prefix}/updates/p/${p.id}</loc><lastmod>${p.editedAt || p.publishedAt}</lastmod></url>`);
    return send(res, 200, 'application/xml; charset=utf-8', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.join('')}</urlset>`, 300);
  }
  const before = q.get('before');
  const r = await listPosts({ limit: Math.min(Math.max(Number.parseInt(q.get('limit') || '12', 10) || 12, 1), 24), before: before && !Number.isNaN(Date.parse(before)) ? new Date(before).toISOString() : null });
  return send(res, 200, 'application/json; charset=utf-8', JSON.stringify(r), r.ok ? 60 : 15);
};
module.exports._test = { paragraphs, langOf, day, clip };
