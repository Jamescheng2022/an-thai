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

// Copy public asset and content directories (exclude internal studio/, api/, review-only leads, raw cases registry, rights-held external case banners, unlinked legacy draft downloads, and non-default presets retained only in themes/ library; V1.1 branch includes sourcerating-embed-adapter.js & sr-bridge-mock.js)
if (fs.existsSync(path.join(root, 'assets'))) {
  const heldCasesDir = path.join(root, 'assets', 'images', 'cases');
  const legacyDownloadsDir = path.join(root, 'assets', 'downloads');
  const unusedPresetDirs = [
    path.join(root, 'assets', 'themes', 'presets', 'cinematic'),
    path.join(root, 'assets', 'themes', 'presets', 'storytelling'),
  ];
  fs.cpSync(path.join(root, 'assets'), path.join(output, 'assets'), {
    recursive: true,
    filter: (src) =>
      src !== heldCasesDir && !src.startsWith(heldCasesDir + path.sep) &&
      src !== legacyDownloadsDir && !src.startsWith(legacyDownloadsDir + path.sep) &&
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

// Run full insights compiler (compiles content/insights/*.json into full articles in dist/insights/)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-insights.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Run V1.0 cases compiler (compiles verified reference cases + AI similarity index into dist/cases/, /zh/cases/, /th/cases/)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-cases.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Run static verified Updates compiler (dist/updates/ + homepage #latestUpdates)
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/build-updates.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

// Reconcile full dist/sitemap.xml, dist/llms.txt, and client CTA slug allowlist cleanly
require('node:child_process').execFileSync('python3', [path.join(root, 'scripts/finalize-seo.py')], {stdio:'inherit', env: {...process.env, PYTHONUTF8: '1'}});

const brochuresCfg = JSON.parse(fs.readFileSync(path.join(root, 'assets/data/brochures.json'), 'utf8'));
const publishedBrochureUnits = new Set(
  (brochuresCfg.brochures || [])
    .filter((b) => b && b.published === true && typeof b.unit === 'string' && b.unit.trim())
    .map((b) => b.unit.trim())
);

function stripBalancedElements(html, tagName, openPredicate) {
  const openTagRe = new RegExp(`<${tagName}\\b[^>]*>`, 'gi');
  const tokenRe = new RegExp(`<(\/?)${tagName}(?=[\\s/>])[^>]*>`, 'gi');
  let result = '';
  let cursor = 0;
  openTagRe.lastIndex = 0;
  let match;
  while ((match = openTagRe.exec(html)) !== null) {
    if (match.index < cursor) continue;
    const openTag = match[0];
    if (!openPredicate(openTag)) continue;
    result += html.slice(cursor, match.index);
    if (/\/>\s*$/.test(openTag)) {
      cursor = match.index + openTag.length;
      openTagRe.lastIndex = cursor;
      continue;
    }
    tokenRe.lastIndex = match.index + openTag.length;
    let depth = 1;
    let tok;
    let endIdx = match.index + openTag.length;
    while ((tok = tokenRe.exec(html)) !== null) {
      if (tok[1] === '/') depth -= 1;
      else if (!/\/>\s*$/.test(tok[0])) depth += 1;
      if (depth === 0) {
        endIdx = tok.index + tok[0].length;
        break;
      }
    }
    if (depth !== 0) {
      throw new Error(`Unbalanced <${tagName}> while stripping public release surface`);
    }
    while (html[endIdx] === '\r' || html[endIdx] === '\n') endIdx += 1;
    cursor = endIdx;
    openTagRe.lastIndex = cursor;
  }
  return result + html.slice(cursor);
}

// One release switch controls optional customer-facing product surfaces.
// Keep the implementation and backend intact so the AI desk can be re-enabled later.
function applyReleaseFeatures(dir) {
  const featureScript = `<script>window.ANTHAI_FEATURES=Object.freeze(${JSON.stringify(features)});</script>`;
  const aiScriptTags = [
    /<script\b[^>]*\bsrc=["'][^"']*\/sr-bridge-mock\.js(?:\?[^"']*)?["'][^>]*>\s*<\/script>\s*/gi,
    /<script\b[^>]*\bsrc=["'][^"']*\/sourcerating-embed-adapter\.js(?:\?[^"']*)?["'][^>]*>\s*<\/script>\s*/gi
  ];
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      applyReleaseFeatures(file);
      continue;
    }
    if (!entry.isFile() || !entry.name.endsWith('.html')) continue;
    let html = fs.readFileSync(file, 'utf8');
    if (!/<\/head>/i.test(html)) throw new Error(`Missing head in ${file}`);
    if (!html.includes('window.ANTHAI_FEATURES')) {
      html = html.replace(/<\/head>/i, `${featureScript}\n</head>`);
    }
    // Projects are not ready for public navigation. Keep route and source intact.
    // Remove legacy entry points from all generated/localized/article pages.
    html = html.replace(/<a\b[^>]*\bdata-i18n=["']navCases["'][^>]*>[\s\S]*?<\/a>\s*/gi, '');
    // Strip empty unit brochure shelves so pages without published PDFs show zero placeholders without JS.
    html = stripBalancedElements(html, 'section', (tag) => {
      if (!/\bclass=["'][^"']*\bbrochure-shelf\b/i.test(tag)) return false;
      const m = /\bdata-brochure-unit=["']([^"']+)["']/i.exec(tag);
      return Boolean(m && !publishedBrochureUnits.has(m[1]));
    });
    if (features.aiCustomerService !== true) {
      for (const pattern of aiScriptTags) html = html.replace(pattern, '');
      html = stripBalancedElements(html, 'div', (tag) => (
        /\bid=["']deskDrawer["']/i.test(tag) ||
        /\bclass=["'][^"']*\bbottom-bar\b/i.test(tag) ||
        /\bclass=["'][^"']*\bdesk-btn\b/i.test(tag) ||
        /\bdata-open-desk\b/i.test(tag)
      ));
      html = stripBalancedElements(html, 'section', (tag) => (
        /\bid=["']fieldUpdatesSection["']/i.test(tag) ||
        /\bclass=["'][^"']*\bdesk-btn\b/i.test(tag)
      ));
      html = stripBalancedElements(html, 'button', (tag) => (
        /\bdata-open-desk\b/i.test(tag) || /\bclass=["'][^"']*\bdesk-btn\b/i.test(tag)
      ));
      html = stripBalancedElements(html, 'a', (tag) => (
        /\bdata-open-desk\b/i.test(tag) || /\bclass=["'][^"']*\bdesk-btn\b/i.test(tag)
      ));
    }
    fs.writeFileSync(file, html);
  }
}
applyReleaseFeatures(output);

function verifyPublicParity(dir) {
  const legacyOrRedirectPages = new Set([
    'powder-equipment.html', 'zh/powder-equipment.html', 'th/powder-equipment.html',
    'services.html', 'zh/services.html', 'th/services.html',
    'equipment.html', 'zh/equipment.html', 'th/equipment.html',
    'portfolio.html', 'zh/portfolio.html', 'th/portfolio.html',
  ]);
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
    if (features.aiCustomerService !== true) {
      for (const marker of ['id="deskDrawer"', 'class="bottom-bar"', 'id="fieldUpdatesSection"', 'data-open-desk']) {
        if (html.includes(marker)) throw new Error(`Inactive chat UI marker ${marker} leaked into ${rel}`);
      }
    }
    if (!rel.endsWith('powder-equipment.html')) {
      for (const reqText of ['1339', '10800', '3201/68', '0105568029775', 'about.html#credentials', 'https://coe.or.th/', 'https://datawarehouse2.dbd.go.th/']) {
        if (!html.includes(reqText)) throw new Error(`Footer parity check failed (${reqText}) on ${rel}`);
      }
    }
    if (!legacyOrRedirectPages.has(rel) && !rel.endsWith('404.html')) {
      const menuMatches = html.match(/id="desktopServicesMenu"[\s\S]*?<\/div>/);
      if (!menuMatches || (menuMatches[0].match(/role="menuitem"/g) || []).length !== 5) {
        throw new Error(`Header desktop Services dropdown must have 5 items on ${rel}`);
      }
      const mobMatches = html.match(/id="mobileServicesPanel"[\s\S]*?<\/div>/);
      if (!mobMatches || (mobMatches[0].match(/<a\b/g) || []).length !== 5) {
        throw new Error(`Header mobile Services panel must have 5 items on ${rel}`);
      }
    }
    if (rel === 'contact.html' || rel === 'zh/contact.html' || rel === 'th/contact.html') {
      const cRouteMatch = /<select\b[^>]*\bid=["']cRoute["'][^>]*>([\s\S]*?)<\/select>/i.exec(html);
      if (!cRouteMatch || (cRouteMatch[1].match(/<option\b/gi) || []).length !== 5) {
        throw new Error(`Contact form #cRoute must expose 5 business units on ${rel}`);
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

console.log('Static website packaged in dist, including V5.3 Services, Cases & Insights (Studio isolated for internal staging).');
