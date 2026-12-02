# AN-THAI SEO & GEO Checklist (`ANTHAI_SEO_GEO_CHECKLIST.md`)

- **Owner**: Gemini Hydra High (Implementation) / Claude Sonnet 5.5 medium (Acceptance)
- **Last Reviewed**: 2026-12-02
- **Analytics Baseline**: [docs/analytics-google-activation.md](../analytics-google-activation.md) · [docs/release/V1.1-SEO-ASSET-CHECK.md](../release/V1.1-SEO-ASSET-CHECK.md)

---

## 1. Sitewide Technical SEO & Crawlability Gate

- [ ] **`robots.txt` Clean**: Allows public crawling (`User-agent: *`, `Allow: /`), blocks only `/cases/case-template.html` and `/studio/`, references `Sitemap: https://an-thai.com/sitemap.xml` and `# AI-readable company facts: https://an-thai.com/llms.txt`. Preview builds keep `Disallow: /` + `noindex, nofollow`.
- [ ] **`sitemap.xml` Complete & Canonical-Only**: Generated from actual built `dist/` files via `scripts/finalize-seo.py`:
  - Includes root EN pages, localized `/zh/` & `/th/` pages (and localized insight indexes), `/insights/`, every published `/insights/<slug>.html`, `/updates/`, every published `/updates/<slug>.html`, and any verified localized article/update pages.
  - Excludes `404.html`, 301/308 redirect stubs (`/insights.html`, `/services.html`, `/equipment.html`, `/portfolio.html`, `/powder-equipment.html`), `_qa/`, `studio/`, `drafts/`, and hidden `/cases/`.
  - Uses actual content `date` for `<lastmod>` on articles and updates.
- [ ] **No Redirect Targets in Links or `llms.txt`**: Internal nav, canonicals, and `llms.txt` link directly to `/insights/` and `/cement-mining-equipment.html` (never `/insights.html` or `/powder-equipment.html`).
- [ ] **Canonical & `hreflang` Hygiene**:
  - Root & index pages carry exact self-canonical + symmetric `en`, `zh-CN`, `th`, `x-default` alternates.
  - Standalone articles/updates carry exact self-canonical + `{en, x-default}` plus only locales where `reviewed === true` exists on disk.
- [ ] **Security & Performance Headers**: `vercel.json` retains `nosniff`, `DENY`, `strict-origin-when-cross-origin`, and asset caching.

---

## 2. Per-Publish Content & Schema Gate (Articles & Updates)

- [ ] **Title & Meta Description**: Meta `description` $\le 160$ characters (concise buyer problem + outcome). Unique `<h1>` per page.
- [ ] **Answer-First GEO Block**: First 40–60 words directly answer the primary buyer/engineering question so AI answer engines (ChatGPT, Perplexity, Google AI Overviews, Bing Copilot) can accurately cite AN-THAI.
- [ ] **Structured Data (JSON-LD)**:
  - Root/Service pages: `Organization` + `ProfessionalService` (address: `1339 Arwan Building, Pracharat 1 Rd, Wongsawang, Bangsue District, Bangkok 10800, Thailand` — never registered address).
  - Articles: `Article` + `BreadcrumbList` + `FAQPage` (when FAQs exist).
  - Updates: `NewsArticle` (or `Article`) + `BreadcrumbList`.
- [ ] **Bidirectional Internal Links**:
  - Article/Update links cleanly to its corresponding business page (`/testing.html`, `/steel-procurement.html`, `/cement-mining-equipment.html`, `/testing-instruments.html`), `/brochures.html` (when applicable), and prefilled `/contact.html?route=...#enquiry-form`.
  - Related insights/updates modules cross-link newer pieces back out to hubs.
- [ ] **Media & Responsive Discipline**: WebP assets preferred, explicit `width`/`height` attributes, descriptive `alt` text, explicit provenance caption/declaration, zero horizontal overflow across 390/768/1024/1440px.

---

## 3. GEO (`llms.txt`) & AI Search Attribution Gate

- [ ] **`llms.txt` Accuracy**: Dynamically appends verified published Insights and published Updates URLs/titles without inventing distributor, OEM, accredited-lab, or unverified project claims.
- [ ] **Non-PII Analytics & AI Referral Monitoring (`site.js` & `inject-analytics.cjs`)**:
  - Consent-gated GA4 (`G-6PQ8Q9TQGJ`, `VERCEL_ENV=production` only; `ad_storage=denied`).
  - Delegated `data-track` & attribution triggers via `window.ANTHAI_TRACK`:
    - `ai_referral`: fired once per session when `document.referrer` host or `utm_source` matches verified AI search hosts (`chatgpt.com`, `chat.openai.com`, `perplexity.ai`, `claude.ai`, `gemini.google.com`, `copilot.microsoft.com`, `bing.com`, `you.com`, `phind.com`).
    - `brochure_view` / `brochure_download`: tracks brochure ID and unit.
    - `content_cta_click`: tracks `content_type` (`insight`|`update`), `slug`, `unit`, and `cta_target`.
    - `rfq_submit_success` / `email_click` / `phone_click` / `whatsapp_click` / `contact_click` / `brief_copied`.
  - **Zero PII**: never pass email, phone, company name, or message text into GA4 payloads.

---

## 4. External Owner Analytics Gates (Read-Only Pending)

- **GSC Domain Property (`an-thai.com`)**: Verified in Owner console; sitemap `https://an-thai.com/sitemap.xml` submitted; Agent read-only access currently **UNKNOWN** (`OWNER_GATES #6`).
- **GA4 (`560768888` / `G-6PQ8Q9TQGJ`)**: Tag code ready; live Production env var + Viewer service-account access for automated weekly PDCA readback remains **UNKNOWN** until Owner grants read-only access.
