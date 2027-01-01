// Company posts from SR Chat (config/features.json → companyPosts). Adds the hidden-until-filled blocks to the home,
// updates and feed pages, and writes the page frame the post pages use (api/_lib/post-shell.json).
// The frame is committed, because a Vercel function can't count on reading this build's output. If the site's header or
// footer changed, this build rewrites it here; on Vercel it stops instead, so an old frame is never published.
// Way back: companyPosts.enabled = false. The blocks, pages and sitemap line are then gone.
const fs = require('node:fs');
const path = require('node:path');

const W = {
  en: { dir: '', title: 'Company updates', all: 'All updates', more: 'Load more', older: 'Technical releases' },
  zh: { dir: 'zh', title: '公司动态', all: '查看全部动态', more: '加载更多', older: '技术资料' },
  th: { dir: 'th', title: 'ข่าวสารบริษัท', all: 'ดูทั้งหมด', more: 'โหลดเพิ่ม', older: 'เอกสารเทคนิค' },
};
const css = '<link rel="stylesheet" href="/assets/css/company-posts.css">';
const js = '<script defer src="/assets/js/company-posts.js"></script>';

module.exports = function buildCompanyPosts(root, output, config) {
  const shellFile = path.join(root, 'api/_lib/post-shell.json');
  if (!config || config.enabled !== true) { console.log('Company posts are off'); return; }
  if (new URL(config.baseUrl).protocol !== 'https:' || !/^co-[a-z0-9]+-[a-z0-9]+$/.test(String(config.workspace || ''))) throw new Error('Invalid companyPosts config');

  const shell = {};
  for (const [lang, w] of Object.entries(W)) {
    const dir = path.join(output, w.dir), prefix = w.dir ? `/${w.dir}` : '';
    const block = (kind, more = '') => `<section class="section" data-company-posts="${kind}" hidden><div class="container"><div class="cp-bar"><h2 class="h2">${w.title}</h2>${kind === 'all' ? '' : `<a class="unit-link" href="${prefix}/updates/index.html">${w.all} →</a>`}</div><div class="cp-grid"></div>${more}</div></section>`;
    const put = (file, find, make) => {
      const f = path.join(dir, file), html = fs.readFileSync(f, 'utf8');
      const out = html.replace(find, make).replace('</head>', `${css}\n</head>`).replace(/<\/body>/i, `${js}\n</body>`);
      if (out.split('data-company-posts=').length !== 2 || !out.includes(css) || !out.includes(js)) throw new Error(`companyPosts: no place found in ${f}`);
      fs.writeFileSync(f, out);
    };

    // The frame comes first, from the updates page as it is without any block: same header, menu, footer and chat button.
    const page = fs.readFileSync(path.join(dir, 'updates/index.html'), 'utf8');
    // The analytics tag is only in production builds (scripts/inject-analytics.cjs), so the frame leaves it out and api/updates.js adds it.
    let frame = page.replace(/<script id="ga4-loader"[^>]*><\/script>\s*/, '').replace(/<main\b[\s\S]*<\/main>/, '<!--POST_MAIN-->')
      .replace(/<title>[\s\S]*?<\/title>\s*/i, '<!--POST_HEAD-->\n').replace(/<link rel="(?:canonical|alternate)"[^>]*>\s*/g, '')
      .replace(/<meta (?:name="(?:description|robots|twitter:[a-z]+)"|property="og:[a-z_:]+")[^>]*>\s*/g, '').replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>\s*/g, '')
      .replace('</head>', `${css}\n</head>`).replace(/<\/body>/i, `${js}\n</body>`);
    if (!frame.includes('<!--POST_MAIN-->') || !frame.includes('<!--POST_HEAD-->') || (frame.match(/data-language="/g) || []).length < 3) throw new Error(`companyPosts: bad frame for ${lang}`);
    shell[lang] = { html: frame };

    put('index.html', '<section id="latestUpdates"', (m) => `${block('home')}\n    ${m}`);
    put('insights/index.html', /<main id="main-content">/, (m) => `${m}\n${block('feed')}`);
    put('updates/index.html', /(<section class="page-hero">[\s\S]*?<\/section>)(<section class="section"><div class="container">)/, (_, hero, next) => `${hero}${block('all', `<div class="cp-load"><button type="button" data-more hidden>${w.more}</button></div>`)}${next}<div class="cp-bar"><h2 class="h2">${w.older}</h2></div>`);
  }

  const now = JSON.stringify(shell) + '\n', was = fs.existsSync(shellFile) ? fs.readFileSync(shellFile, 'utf8') : '';
  if (now !== was) {
    if (process.env.VERCEL) throw new Error('api/_lib/post-shell.json is older than the site header or footer: run node scripts/build-static.cjs and commit it');
    fs.writeFileSync(shellFile, now);
    console.log('api/_lib/post-shell.json rewritten: commit it with this change');
  }
  const robots = path.join(output, 'robots.txt');
  fs.writeFileSync(robots, `${fs.readFileSync(robots, 'utf8').trimEnd()}\nSitemap: https://an-thai.com/updates/posts.xml\n`);
  console.log('PASS: company posts blocks added to 9 pages');
};
