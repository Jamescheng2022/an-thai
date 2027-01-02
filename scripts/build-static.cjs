// Package only public website files. No dependencies or framework build.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'dist');
const features = JSON.parse(fs.readFileSync(path.join(root, 'config/features.json'), 'utf8'));
const files = [
  'index.html', 'about.html', 'contact.html', 'testing.html', 'data-centers.html',
  'steel-procurement.html', 'cement-mining-equipment.html', 'powder-equipment.html', 'testing-instruments.html',
  'brochures.html', 'services.html', 'equipment.html', 'portfolio.html', 'insights.html',
  '404.html', 'favicon.ico', 'robots.txt', 'sitemap.xml', 'llms.txt'
];
for (const file of files) {
  if (!fs.statSync(path.join(root, file)).isFile()) throw new Error(`Missing ${file}`);
}
fs.rmSync(output, {recursive: true, force: true});
fs.mkdirSync(output, {recursive: true});
for (const file of files) fs.copyFileSync(path.join(root, file), path.join(output, file));

// SR Chat website proof: SR Chat checks https://an-thai.com/.well-known/sourcerating-verify.txt for the code it gave
// the company. Only this one file is published from .well-known/.
const srProof = path.join(root, '.well-known', 'sourcerating-verify.txt');
if (fs.existsSync(srProof)) {
  const proof = fs.readFileSync(srProof, 'utf8');
  if (!/^sourcerating-verify=[0-9a-f]{32}\s*$/.test(proof)) throw new Error('Bad .well-known/sourcerating-verify.txt');
  fs.mkdirSync(path.join(output, '.well-known'), {recursive: true});
  fs.copyFileSync(srProof, path.join(output, '.well-known', 'sourcerating-verify.txt'));
}

// Copy public asset and content directories (exclude internal studio/, api/, review-only leads, raw cases registry, rights-held external case banners, unlinked legacy draft downloads, and non-default presets retained only in themes/ library; V1.1 branch includes sourcerating-embed-adapter.js & sr-bridge-mock.js)
if (fs.existsSync(path.join(root, 'assets'))) {
  const heldCasesDir = path.join(root, 'assets', 'images', 'cases');
  const legacyDownloadsDir = path.join(root, 'assets', 'downloads');
  // Retired editorial photographs remain in source history, not the public artifact.
  const retiredPhotos = new Set(["field-instruments.webp","field-instruments-small.webp","enrichment/lab-triaxial-shear-small.webp", "enrichment/lab-triaxial-shear.webp", "enrichment/se-bored-piling-rig.webp", "enrichment/geotech-cpt-lab-small.webp", "enrichment/geotech-cpt-lab.webp", "enrichment/kentledge-reference-full-system-small.webp", "enrichment/kentledge-reference-full-system.webp", "insights/bored-pile-csl-rebar-cage.webp", "insights/bored-pile-cage-installation.webp", "insights/bored-pile-core-drilling-verification.webp", "insights/bored-pile-csl-debonding-cover.webp", "insights/load-frame-extensometer.webp", "insights/bored-pile-core-compression-test.webp", "insights/static-load-vs-pda-thailand-pile-capacity-china-large-bags-field-photo.webp"].map((p) => path.join(root, 'assets', 'images', p)));
  const unusedPresetDirs = [
    path.join(root, 'assets', 'themes', 'presets', 'cinematic'),
    path.join(root, 'assets', 'themes', 'presets', 'storytelling'),
  ];
  fs.cpSync(path.join(root, 'assets'), path.join(output, 'assets'), {
    recursive: true,
    filter: (src) =>
      src !== heldCasesDir && !src.startsWith(heldCasesDir + path.sep) &&
      src !== legacyDownloadsDir && !src.startsWith(legacyDownloadsDir + path.sep) &&
      !retiredPhotos.has(src) &&
      !unusedPresetDirs.some((d) => src === d || src.startsWith(d + path.sep))
  });
}
// Publish only approved PDFs listed in assets/data/brochures.json (excludes unmerged draft PDFs)
{
  const brochuresCfg = JSON.parse(fs.readFileSync(path.join(root, 'assets/data/brochures.json'), 'utf8'));
  const dlOut = path.join(output, 'assets', 'downloads');
  fs.mkdirSync(dlOut, { recursive: true });
  for (const b of (brochuresCfg.brochures || [])) {
    if (!b || b.published !== true) continue;
    if (!/^[a-z0-9-]+$/.test(String(b.id || ''))) throw new Error(`Invalid brochure id: ${b.id}`);
    if (typeof b.pdf !== 'string' || !b.pdf.startsWith('/assets/downloads/') || b.pdf.includes('..')) {
      throw new Error(`Invalid brochure pdf path: ${b.pdf}`);
    }
    if (typeof b.thumb !== 'string' || !b.thumb.startsWith('/assets/images/brochures/') || b.thumb.includes('..')) {
      throw new Error(`Invalid brochure thumb path: ${b.thumb}`);
    }
    const srcPdf = path.join(root, b.pdf.replace(/^\/+/, ''));
    const srcThumb = path.join(root, b.thumb.replace(/^\/+/, ''));
    if (!fs.statSync(srcPdf).isFile()) throw new Error(`Missing brochure PDF: ${b.pdf}`);
    if (!fs.statSync(srcThumb).isFile()) throw new Error(`Missing brochure thumbnail: ${b.thumb}`);
    fs.copyFileSync(srcPdf, path.join(dlOut, path.basename(srcPdf)));
  }
}
if (fs.existsSync(path.join(root, 'cases'))) fs.cpSync(path.join(root, 'cases'), path.join(output, 'cases'), {recursive: true});
// Authoring content/ JSONs and pre-rendered updates/ HTML are excluded from blind copy; verified outputs are compiled cleanly below.
if (fs.existsSync(path.join(root, 'insights'))) fs.cpSync(path.join(root, 'insights'), path.join(output, 'insights'), {recursive: true});

// Run localizer (generates static /zh/ and /th/ pages)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/localize.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});
require('./build-corporate-film.cjs')(root, output, features.corporateFilm);

// Run full insights compiler (compiles content/insights/*.json into full articles in dist/insights/)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-insights.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Run V1.0 cases compiler (compiles verified reference cases + AI similarity index into dist/cases/, /zh/cases/, /th/cases/)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-cases.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Run static verified Updates compiler (dist/updates/ + homepage #latestUpdates)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-updates.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Build Services hub (dist/services/, /zh/services/, /th/services/)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-services-hub.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Compile specialised engineering detail pages and contextual links
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-expanded-services.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Reconcile full dist/sitemap.xml, dist/llms.txt, and client CTA slug allowlist cleanly
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/finalize-seo.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

const brochuresCfg = JSON.parse(fs.readFileSync(path.join(root, 'assets/data/brochures.json'), 'utf8'));
const publishedBrochures = (brochuresCfg.brochures || []).filter((b) => b && b.published === true);
const publishedBrochureByUnit = new Map();
for (const b of publishedBrochures) {
  if (typeof b.unit !== 'string' || !b.unit.trim()) continue;
  const u = b.unit.trim();
  if (!publishedBrochureByUnit.has(u)) publishedBrochureByUnit.set(u, []);
  publishedBrochureByUnit.get(u).push(b);
}

const BROCHURE_UI = {
  EN: { viewBtn: 'View Brochure', downloadBtn: 'Download PDF', standaloneBtn: 'Standalone Link', pagesUnit: 'pages' },
  ZH: { viewBtn: '在线阅读', downloadBtn: '下载 PDF', standaloneBtn: '独立阅读链接', pagesUnit: '页' },
  TH: { viewBtn: 'อ่านออนไลน์', downloadBtn: 'ดาวน์โหลด PDF', standaloneBtn: 'ลิงก์อ่านเฉพาะหน้า', pagesUnit: 'หน้า' },
};

function escHtml(v) {
  return String(v == null ? '' : v)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function pickLocalized(obj, lang) {
  if (!obj || typeof obj !== 'object') return '';
  return obj[lang] || obj.EN || '';
}

function renderBrochureCardHtml(doc, lang) {
  const ui = BROCHURE_UI[lang] || BROCHURE_UI.EN;
  const title = pickLocalized(doc.title, lang);
  const summary = pickLocalized(doc.summary, lang);
  const fileLangLabel = (doc.fileLanguageLabel && pickLocalized(doc.fileLanguageLabel, lang)) || doc.fileLanguage || '';
  const langPrefix = lang === 'ZH' ? '/zh' : lang === 'TH' ? '/th' : '';
  const standaloneHref = `${langPrefix}/brochures.html?doc=${encodeURIComponent(doc.id)}`;
  const metaLine = `${escHtml(fileLangLabel)} · ${escHtml(doc.pages)} ${escHtml(ui.pagesUnit)} · ${escHtml(doc.fileSize)}`;
  return (
    `<article class="brochure-card" data-brochure-card="${escHtml(doc.id)}">` +
      `<a href="${escHtml(doc.pdf)}" class="brochure-thumb" data-brochure-open="${escHtml(doc.id)}" aria-label="${escHtml(ui.viewBtn + ': ' + title)}">` +
        `<img src="${escHtml(doc.thumb)}" alt="${escHtml(title)}" width="${escHtml(doc.thumbWidth || 420)}" height="${escHtml(doc.thumbHeight || 594)}" loading="lazy" decoding="async" />` +
      `</a>` +
      `<div class="brochure-card-body">` +
        `<div class="brochure-meta">` +
          `<span class="tag-pill">${escHtml(fileLangLabel)}</span>` +
          `<span class="mono brochure-meta-size">${escHtml(doc.pages)} ${escHtml(ui.pagesUnit)} · ${escHtml(doc.fileSize)}</span>` +
        `</div>` +
        `<h3 class="h3">${escHtml(title)}</h3>` +
        `<p class="muted brochure-summary">${escHtml(summary)}</p>` +
        `<div class="brochure-actions">` +
          `<a href="${escHtml(doc.pdf)}" class="btn btn-accent" data-brochure-open="${escHtml(doc.id)}">${escHtml(ui.viewBtn)}</a>` +
          `<a href="${escHtml(doc.pdf)}" download class="btn btn-outline" data-brochure-download="${escHtml(doc.id)}">${escHtml(ui.downloadBtn)}</a>` +
          `<a href="${escHtml(standaloneHref)}" class="brochure-ext-link mono" title="${metaLine}">${escHtml(ui.standaloneBtn)} →</a>` +
        `</div>` +
      `</div>` +
    `</article>`
  );
}

function decodeHtmlAttrEntities(s) {
  return String(s || '')
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&');
}

function parseAttributes(attrText) {
  const attrs = Object.create(null);
  const re = /([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let m;
  while ((m = re.exec(attrText)) !== null) {
    const key = m[1].toLowerCase();
    const rawVal = m[2] !== undefined ? m[2] : (m[3] !== undefined ? m[3] : (m[4] !== undefined ? m[4] : ''));
    if (!(key in attrs)) attrs[key] = decodeHtmlAttrEntities(rawVal);
  }
  return attrs;
}

const VOID_TAGS = new Set([
  'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
  'link', 'meta', 'param', 'source', 'track', 'wbr',
]);

function scanHtmlTokens(html) {
  const tokens = [];
  const len = html.length;
  let i = 0;
  let textStart = 0;
  const flushText = (end) => {
    if (end > textStart) {
      tokens.push({ type: 'text', start: textStart, end, raw: html.slice(textStart, end) });
    }
  };
  while (i < len) {
    const lt = html.indexOf('<', i);
    if (lt === -1) break;
    if (html.startsWith('<!--', lt)) {
      flushText(lt);
      const endComment = html.indexOf('-->', lt + 4);
      const end = endComment === -1 ? len : endComment + 3;
      tokens.push({ type: 'comment', start: lt, end, raw: html.slice(lt, end) });
      i = textStart = end;
      continue;
    }
    if (html.startsWith('<!', lt) || html.startsWith('<?', lt)) {
      flushText(lt);
      const gt = html.indexOf('>', lt + 2);
      const end = gt === -1 ? len : gt + 1;
      tokens.push({ type: 'decl', start: lt, end, raw: html.slice(lt, end) });
      i = textStart = end;
      continue;
    }
    const nextChar = html[lt + 1];
    if (!nextChar || !/[a-zA-Z/]/.test(nextChar)) {
      i = lt + 1;
      continue;
    }
    flushText(lt);
    let j = lt + 1;
    let quote = '';
    while (j < len) {
      const ch = html[j];
      if (quote) {
        if (ch === quote) quote = '';
      } else if (ch === '"' || ch === "'") {
        quote = ch;
      } else if (ch === '>') {
        break;
      }
      j += 1;
    }
    const end = j < len ? j + 1 : len;
    const raw = html.slice(lt, end);
    const isClose = raw[1] === '/';
    const nameMatch = isClose ? /^<\/\s*([a-zA-Z0-9:-]+)/.exec(raw) : /^<\s*([a-zA-Z0-9:-]+)/.exec(raw);
    const tagName = nameMatch ? nameMatch[1].toLowerCase() : '';
    if (isClose) {
      tokens.push({ type: 'endtag', tagName, start: lt, end, raw });
      i = textStart = end;
      continue;
    }
    const selfClosing = VOID_TAGS.has(tagName) || /\/\s*>$/.test(raw);
    const attrSlice = raw.slice(nameMatch ? nameMatch[0].length : 1, selfClosing ? raw.replace(/\/\s*>$/, '').length : raw.length - 1);
    tokens.push({
      type: 'tag',
      tagName,
      attrs: parseAttributes(attrSlice),
      selfClosing,
      start: lt,
      end,
      raw,
    });
    if ((tagName === 'script' || tagName === 'style') && !selfClosing) {
      const closeRe = new RegExp(`</\\s*${tagName}\\s*>`, 'i');
      const rest = html.slice(end);
      const cm = closeRe.exec(rest);
      if (cm) {
        const innerEnd = end + cm.index;
        if (innerEnd > end) {
          tokens.push({ type: 'text', start: end, end: innerEnd, raw: html.slice(end, innerEnd) });
        }
        const closeEnd = innerEnd + cm[0].length;
        tokens.push({ type: 'endtag', tagName, start: innerEnd, end: closeEnd, raw: cm[0] });
        i = textStart = closeEnd;
        continue;
      }
    }
    i = textStart = end;
  }
  flushText(len);
  return tokens;
}

function hasClassToken(token, className) {
  const cls = token && token.attrs && token.attrs.class;
  if (!cls) return false;
  return cls.split(/\s+/).includes(className);
}

function findMatchingEndIndex(tokens, openIdx) {
  const open = tokens[openIdx];
  if (open.selfClosing) return openIdx;
  const target = open.tagName;
  let depth = 1;
  for (let i = openIdx + 1; i < tokens.length; i += 1) {
    const t = tokens[i];
    if (t.tagName !== target) continue;
    if (t.type === 'tag' && !t.selfClosing) depth += 1;
    else if (t.type === 'endtag') {
      depth -= 1;
      if (depth === 0) return i;
    }
  }
  throw new Error(`Unbalanced <${target}> at offset ${open.start}`);
}

function stripMatchingElements(html, predicate) {
  const tokens = scanHtmlTokens(html);
  const ranges = [];
  for (let i = 0; i < tokens.length; i += 1) {
    const tok = tokens[i];
    if (tok.type !== 'tag' || !predicate(tok)) continue;
    const endIdx = findMatchingEndIndex(tokens, i);
    let endOffset = tokens[endIdx].end;
    while (html[endOffset] === '\r' || html[endOffset] === '\n') endOffset += 1;
    ranges.push([tok.start, endOffset]);
    i = endIdx;
  }
  if (!ranges.length) return html;
  let out = '';
  let cursor = 0;
  for (const [s, e] of ranges) {
    out += html.slice(cursor, s);
    cursor = e;
  }
  return out + html.slice(cursor);
}

function removeHiddenAttribute(openTag) {
  return openTag.replace(/\s+hidden(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?(?=[\s/>])/i, '');
}

function syncPublishedBrochureShelves(html, relPath) {
  const lang = relPath.startsWith('zh/') ? 'ZH' : relPath.startsWith('th/') ? 'TH' : 'EN';
  const tokens = scanHtmlTokens(html);
  const edits = [];
  for (let i = 0; i < tokens.length; i += 1) {
    const tok = tokens[i];
    if (tok.type !== 'tag' || tok.tagName !== 'section') continue;
    if (!hasClassToken(tok, 'brochure-shelf')) continue;
    const unit = (tok.attrs['data-brochure-unit'] || '').trim();
    if (!unit) continue;
    const endIdx = findMatchingEndIndex(tokens, i);
    const docs = publishedBrochureByUnit.get(unit) || [];
    if (docs.length === 0) {
      let endOffset = tokens[endIdx].end;
      while (html[endOffset] === '\r' || html[endOffset] === '\n') endOffset += 1;
      edits.push({ start: tok.start, end: endOffset, replacement: '' });
    } else {
      if ('hidden' in tok.attrs) {
        edits.push({ start: tok.start, end: tok.end, replacement: removeHiddenAttribute(tok.raw) });
      }
      for (let j = i + 1; j < endIdx; j += 1) {
        const inner = tokens[j];
        if (inner.type !== 'tag' || !('data-brochure-grid' in inner.attrs)) continue;
        const gridEndIdx = findMatchingEndIndex(tokens, j);
        const gridInner = html.slice(inner.end, tokens[gridEndIdx].start);
        if (!gridInner.trim()) {
          const cardsHtml = docs.map((d) => renderBrochureCardHtml(d, lang)).join('');
          edits.push({ start: inner.end, end: tokens[gridEndIdx].start, replacement: cardsHtml });
        }
        break;
      }
    }
    i = endIdx;
  }
  if (!edits.length) return html;
  edits.sort((a, b) => a.start - b.start);
  let out = '';
  let cursor = 0;
  for (const ed of edits) {
    out += html.slice(cursor, ed.start) + ed.replacement;
    cursor = ed.end;
  }
  return out + html.slice(cursor);
}

// One release switch controls optional customer-facing product surfaces.
// Keep the implementation and backend intact so the AI desk can be re-enabled later.
function applyReleaseFeatures(dir) {
  const featureScript = `<script>window.ANTHAI_FEATURES=Object.freeze(${JSON.stringify(features)});</script>`;
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      applyReleaseFeatures(file);
      continue;
    }
    if (!entry.isFile() || !entry.name.endsWith('.html')) continue;
    const rel = path.relative(output, file).replace(/\\/g, '/');
    let html = fs.readFileSync(file, 'utf8');
    if (!/<\/head>/i.test(html)) throw new Error(`Missing head in ${file}`);
    if (!html.includes('window.ANTHAI_FEATURES')) {
      html = html.replace(/<\/head>/i, `${featureScript}\n</head>`);
    }
    // Projects are not ready for public navigation. Keep route and source intact.
    html = stripMatchingElements(html, (tok) => tok.tagName === 'a' && tok.attrs['data-i18n'] === 'navCases');
    // Render published unit brochure cards cleanly at build time & strip empty unit shelves so zero JS is needed.
    html = syncPublishedBrochureShelves(html, rel);
    if (features.aiCustomerService !== true) {
      html = stripMatchingElements(html, (tok) => (
        tok.tagName === 'script' &&
        typeof tok.attrs.src === 'string' &&
        /\/(?:sr-bridge-mock|sourcerating-embed-adapter)\.js(?:\?|$)/i.test(tok.attrs.src)
      ));
      html = stripMatchingElements(html, (tok) => (
        tok.attrs.id === 'deskDrawer' ||
        tok.attrs.id === 'fieldUpdatesSection' ||
        hasClassToken(tok, 'bottom-bar') ||
        hasClassToken(tok, 'desk-btn') ||
        ('data-open-desk' in tok.attrs)
      ));
    }
    fs.writeFileSync(file, html);
  }
}
applyReleaseFeatures(output);

function resolveLocalServiceHref(href, relPath) {
  if (!href) return '';
  try {
    const resolved = new URL(href, 'https://an-thai.com/' + relPath);
    if (resolved.origin !== 'https://an-thai.com') return resolved.href;
    return resolved.pathname;
  } catch {
    return '';
  }
}

function resolveFullUrl(href, relPath) {
  if (!href) return '';
  try {
    return new URL(href, 'https://an-thai.com/' + relPath).href;
  } catch {
    return '';
  }
}

function verifyPublicParity(dir) {
  const legacyOrRedirectPages = new Set([
    'powder-equipment.html', 'zh/powder-equipment.html', 'th/powder-equipment.html',
    'services.html', 'zh/services.html', 'th/services.html',
    'equipment.html', 'zh/equipment.html', 'th/equipment.html',
    'portfolio.html', 'zh/portfolio.html', 'th/portfolio.html',
  ]);
  const expectedServiceSlugs = [
    'testing.html',
    'steel-procurement.html',
    'cement-mining-equipment.html',
    'testing-instruments.html',
    'data-centers.html',
  ];
  const expectedContactRoutes = [
    '01 Testing & Engineering Services',
    '02 Steel Structures & Procurement',
    '03 Cement & Mining Engineering',
    '04 Testing & Measurement Equipment',
    'Data Center Infrastructure',
  ];
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      verifyPublicParity(file);
      continue;
    }
    if (!entry.isFile() || !entry.name.endsWith('.html')) continue;
    const rel = path.relative(output, file).replace(/\\/g, '/');
    if (rel.startsWith('studio/') || rel.startsWith('_qa/')) continue;
    const html = fs.readFileSync(file, 'utf8');
    const tokens = scanHtmlTokens(html);
    const langPrefix = rel.startsWith('zh/') ? '/zh/' : rel.startsWith('th/') ? '/th/' : '/';

    if (features.aiCustomerService !== true) {
      for (const tok of tokens) {
        if (tok.type !== 'tag') continue;
        if (
          tok.attrs.id === 'deskDrawer' ||
          tok.attrs.id === 'fieldUpdatesSection' ||
          hasClassToken(tok, 'bottom-bar') ||
          hasClassToken(tok, 'desk-btn') ||
          ('data-open-desk' in tok.attrs)
        ) {
          throw new Error(`Inactive chat UI element <${tok.tagName}> leaked into ${rel}`);
        }
      }
    }

    if (!rel.endsWith('powder-equipment.html')) {
      const footerOpenIdx = tokens.findIndex(
        (t) => t.type === 'tag' && t.tagName === 'footer' && hasClassToken(t, 'site-footer')
      );
      if (footerOpenIdx === -1) throw new Error(`Missing <footer class="site-footer"> on ${rel}`);
      const footerEndIdx = findMatchingEndIndex(tokens, footerOpenIdx);
      const footerTokens = tokens.slice(footerOpenIdx, footerEndIdx + 1);
      const footerText = footerTokens.filter((t) => t.type === 'text').map((t) => t.raw).join(' ');
      const footerHrefs = footerTokens
        .filter((t) => t.type === 'tag' && t.tagName === 'a')
        .map((t) => resolveFullUrl(t.attrs.href || '', rel));
      for (const reqText of ['1339 Arwan Building, Pracharat 1 Rd, Wongsawang, Bangsue District, Bangkok 10800, Thailand', '3201/68', '0105568029775']) {
        if (!footerText.includes(reqText)) throw new Error(`Footer parity text check failed (${reqText}) on ${rel}`);
      }
      const expectedAboutCred = `https://an-thai.com${langPrefix}about.html#credentials`;
      if (!footerHrefs.includes(expectedAboutCred)) {
        throw new Error(`Footer parity link missing ${expectedAboutCred} on ${rel}: ${JSON.stringify(footerHrefs)}`);
      }
      if (!footerHrefs.includes('https://coe.or.th/')) {
        throw new Error(`Footer parity link missing https://coe.or.th/ on ${rel}`);
      }
      if (!footerHrefs.includes('https://datawarehouse2.dbd.go.th/')) {
        throw new Error(`Footer parity link missing https://datawarehouse2.dbd.go.th/ on ${rel}`);
      }
    }

    if (!legacyOrRedirectPages.has(rel) && !rel.endsWith('404.html')) {
      const expectedHrefs = expectedServiceSlugs.map((slug) => langPrefix + slug);
      const deskIdx = tokens.findIndex((t) => t.type === 'tag' && t.attrs.id === 'desktopServicesMenu');
      if (deskIdx === -1) throw new Error(`Missing #desktopServicesMenu on ${rel}`);
      const deskEnd = findMatchingEndIndex(tokens, deskIdx);
      const deskHrefs = tokens
        .slice(deskIdx, deskEnd + 1)
        .filter((t) => t.type === 'tag' && t.tagName === 'a' && t.attrs.role === 'menuitem')
        .map((t) => resolveLocalServiceHref(t.attrs.href, rel));
      if (JSON.stringify(deskHrefs) !== JSON.stringify(expectedHrefs)) {
        throw new Error(`Desktop services menu destinations mismatch on ${rel}: ${JSON.stringify(deskHrefs)}`);
      }

      const mobIdx = tokens.findIndex((t) => t.type === 'tag' && t.attrs.id === 'mobileServicesPanel');
      if (mobIdx === -1) throw new Error(`Missing #mobileServicesPanel on ${rel}`);
      const mobEnd = findMatchingEndIndex(tokens, mobIdx);
      const mobHrefs = tokens
        .slice(mobIdx, mobEnd + 1)
        .filter((t) => t.type === 'tag' && t.tagName === 'a')
        .map((t) => resolveLocalServiceHref(t.attrs.href, rel));
      if (JSON.stringify(mobHrefs) !== JSON.stringify(expectedHrefs)) {
        throw new Error(`Mobile services panel destinations mismatch on ${rel}: ${JSON.stringify(mobHrefs)}`);
      }
    }

    if (rel === 'contact.html' || rel === 'zh/contact.html' || rel === 'th/contact.html') {
      const selIdx = tokens.findIndex((t) => t.type === 'tag' && t.tagName === 'select' && t.attrs.id === 'cRoute');
      if (selIdx === -1) throw new Error(`Missing #cRoute on ${rel}`);
      const selEnd = findMatchingEndIndex(tokens, selIdx);
      const opts = tokens
        .slice(selIdx, selEnd + 1)
        .filter((t) => t.type === 'tag' && t.tagName === 'option')
        .map((t) => t.attrs.value || '');
      if (JSON.stringify(opts) !== JSON.stringify(expectedContactRoutes)) {
        throw new Error(`Contact form #cRoute option mismatch on ${rel}: ${JSON.stringify(opts)}`);
      }
    }
  }
}
verifyPublicParity(output);

require('./inject-analytics.cjs')(output);
require('./check-themes.cjs');
{
  const manifest = JSON.parse(fs.readFileSync(path.join(root, 'themes/manifest.json'), 'utf8'));
  const distStylesPath = path.join(output, 'assets/css/styles.css');
  let bundledCss = fs.readFileSync(distStylesPath, 'utf8') + `\n/* anthai-themes-bundled:v${manifest.version} */\n:root{--thb:1;}\n`;
  for (const p of manifest.presets) {
    if (p.id === manifest.defaultTheme) {
      bundledCss += `\n/* preset:${p.id} */\n` + fs.readFileSync(path.join(root, p.css), 'utf8') + '\n';
    }
  }
  fs.writeFileSync(distStylesPath, bundledCss);
}

// Publish AdSense ownership verification across generated and localized pages.
const adsenseMeta = '<meta name="google-adsense-account" content="ca-pub-4813203643604350">';
function addAdSenseVerification(dir) {
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) addAdSenseVerification(file);
    else if (entry.isFile() && entry.name.endsWith('.html')) {
      const html = fs.readFileSync(file, 'utf8');
      if (!html.includes('google-adsense-account')) {
        if (!/<\/head>/i.test(html)) throw new Error(`Missing head in ${file}`);
        fs.writeFileSync(file, html.replace(/<\/head>/i, `${adsenseMeta}\n</head>`));
      }
    }
  }
}
addAdSenseVerification(output);
const srSiteContract = JSON.parse(fs.readFileSync(path.join(root, 'config/sr-site-contract.json'), 'utf8'));
if (srSiteContract.enabled !== false || srSiteContract.chat.enabled !== false) throw new Error('SR live integration requires separate approval');
(function addSrSiteContract(dir) {
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) addSrSiteContract(file);
    else if (entry.isFile() && entry.name.endsWith('.html')) {
      const html = fs.readFileSync(file, 'utf8');
      const data = JSON.stringify(srSiteContract).replace(/</g, '\\u003c');
      if (!html.includes('id="sr-contract"')) fs.writeFileSync(file, html.replace(/<\/body>/i, '<script type="application/json" id="sr-contract">'+data+'</script>\n</body>'));
    }
  }
})(output);
// Visitor inquiry button (SR Chat). Separate from the sr-site-contract feed/chat integration above, which stays off.
// Way back: set srChatInquiry.enabled to false in config/features.json.
const srInquiry = features.srChatInquiry || {};
if (srInquiry.enabled === true) {
  const base = new URL(srInquiry.baseUrl);
  if (base.protocol !== 'https:' || new URL(srInquiry.src).origin !== base.origin) throw new Error('srChatInquiry must load over https from its own base origin');
  if (!/^co-[a-z0-9]+-[a-z0-9]+$/.test(String(srInquiry.workspace || ''))) throw new Error('Invalid srChatInquiry workspace');
  // In the head, so the first press on a contact button already opens the chat (assets/js/sr-chat-entry.js).
  const entryJs = fs.readFileSync(path.join(root, 'assets/js/sr-chat-entry.js'), 'utf8').replace(/^\/\*[\s\S]*?\*\/\s*/, '').trim();
  if (/<\/script/i.test(entryJs)) throw new Error('sr-chat-entry.js can not be put inline');
  const entryTag = `<script id="sr-chat-entry">${entryJs}</script>`;
  // Right after the contact button and async, so no other script on the page can hold it back.
  const tag = `<script async onerror="__srChat.fail()" src="/assets/js/sr-chat-inquiry.js" data-src="${escHtml(srInquiry.src)}" data-base-url="${escHtml(base.origin)}" data-workspace="${escHtml(srInquiry.workspace)}"></script>`;
  let pages = 0;
  (function addInquiryButton(dir) {
    for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
      const file = path.join(dir, entry.name);
      if (entry.isDirectory()) { addInquiryButton(file); continue; }
      if (!entry.isFile() || !entry.name.endsWith('.html')) continue;
      const html = fs.readFileSync(file, 'utf8');
      if (!html.includes('class="m-fab"')) continue; // redirect stubs carry no contact entry
      const out = html.replace(/(<a class="m-fab"[\s\S]*?<\/a>)/, (fab) => `${fab}\n  ${tag}`)
        .replace(/<a class="header-contact"/g, '<a class="header-contact" data-sr-chat-entry="header"')
        .replace(/<\/head>/i, () => `${entryTag}\n</head>`);
      if (!out.includes(tag) || !out.includes(entryTag)) throw new Error(`srChatInquiry: contact button not found in ${file}`);
      // Every "Contact Our Team" button opens the chat. Buttons that carry a business line (?route=, ?type=) keep the form.
      const entries = (out.match(/<a\b[^>]*\bdata-sr-chat-entry=/g) || []).length;
      const name = path.relative(output, file).replace(/\\/g, '/').replace(/^(?:zh|th)\//, '');
      const expected = { 'index.html': 4, 'about.html': 3, '404.html': 2 }[name] || 2;
      if (entries !== expected) throw new Error(`srChatInquiry: ${entries} chat buttons instead of ${expected} in ${file}`);
      fs.writeFileSync(file, out);
      pages += 1;
    }
  })(output);
  if (!pages) throw new Error('srChatInquiry enabled but no page received the button');
  console.log(`PASS: SR Chat inquiry button added to ${pages} pages`);
}
// Company posts written in SR Chat, and the public text the AI reception answers from. Each has its own switch in config/features.json.
require('./build-company-posts.cjs')(root, output, features.companyPosts);
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-assistant-knowledge.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});
fs.writeFileSync(path.join(output, 'ads.txt'), 'google.com, pub-4813203643604350, DIRECT, f08c47fec0942fa0\n');

// Enforce strict noindex + Disallow on Vercel Preview builds (V1.1 isolated staging)
if (process.env.VERCEL_ENV === 'preview') {
  const robotsMeta = '<meta name="robots" content="noindex, nofollow">';
  (function applyPreviewNoIndex(dir) {
    for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
      const file = path.join(dir, entry.name);
      if (entry.isDirectory()) applyPreviewNoIndex(file);
      else if (entry.isFile() && entry.name.endsWith('.html')) {
        let html = fs.readFileSync(file, 'utf8')
          .replace(/<meta\b[^>]*\bname\s*=\s*["']robots["'][^>]*>\s*/gi, '');
        if (!/<\/head>/i.test(html)) throw new Error(`Missing head in ${file}`);
        html = html.replace(/<\/head>/i, `${robotsMeta}\n</head>`);
        fs.writeFileSync(file, html);
      }
    }
  })(output);
  fs.writeFileSync(path.join(output, 'robots.txt'), 'User-agent: *\nDisallow: /\n');
}

require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/check-expanded-services.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

console.log('Static website packaged in dist, including V5.3 Services, Cases & Insights (Studio isolated for internal staging).');
