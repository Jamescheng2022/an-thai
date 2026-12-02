# AN-THAI Content Strategy (`ANTHAI_CONTENT_STRATEGY.md`)

- **Owner**: AN-THAI Operations Lead (Gemini 4 Neon / 3.8 Flash High Lead execution; Codex GPT-6.2 Sol medium technical review; Claude Opus 5.5 medium independent acceptance)
- **Last Reviewed**: 2026-12-02
- **Canonical Baseline**: `origin/main` (`6c6e542`) · `https://an-thai.com/`
- **Linked Standards**:
  - [ANTHAI_INSIGHTS_STANDARD.md](../editorial/ANTHAI_INSIGHTS_STANDARD.md)
  - [PUBLISHED_ARTICLES_LEDGER.md](../editorial/PUBLISHED_ARTICLES_LEDGER.md)
  - [ANTHAI_MASTER_COPY.md](../owner/ANTHAI_MASTER_COPY.md)
  - [config/site-ops.json](../../config/site-ops.json)

---

## 1. Strategic Objective & Non-Redesign Boundary

Upgrade `https://an-thai.com/` from a static corporate showcase into an AI-assisted B2B engineering lead-generation hub—serving simultaneously as AN-THAI Engineering's real commercial inbound engine and the replicable validation template for future SourceRating corporate website operations.

**Hard Boundaries**:
- **No redesign of approved pages**: Preserve the accepted Blueprint theme, layout, navigation, and verified copy from `ANTHAI_MASTER_COPY.md`.
- **Standalone operation first**: Content production, Updates, SEO/GEO, and inquiry capture operate independently of the SourceRating chat room (`config/features.json` keeps `aiCustomerService: false`). Future live bridge integration hooks remain preserved via `content/updates.json` + `#fieldUpdatesSection`.
- **Commercial truth first**: Zero invented clients, test results, prices, delivery guarantees, or unauthorized project/manufacturer claims.

---

## 2. Current State Audit Summary (Baseline `6c6e542`, Audited 2026-12-02)

| Dimension | Verified Baseline Finding | Operational Action Required |
|---|---|---|
| **Live Production Health** | `/` , `/testing.html`, `/steel-procurement.html`, `/cement-mining-equipment.html`, `/testing-instruments.html`, `/brochures.html`, `/insights/`, `/zh/`, `/th/`, `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/api/enquiry`, `/api/inquiry` all return **HTTP 200**. | Maintain 100% green build/E2E gates. |
| **Content Business Mix** | **100% skew**: All 6 published Insights (and open PRs #37/#38) target Unit 01 (`engineering` / pile testing). **0 Articles** exist for Units 02, 03, and 04. | Rebalance immediately: publish Units 02, 03, and 04 Articles until every unit has $\ge 2$ deep articles. |
| **Updates Feed Gap** | `content/updates.json` contains only 3 unverified `draft` items (`UPD-202611-01..03`). `#fieldUpdatesSection` is removed at runtime while `aiCustomerService=false`. Updates lack standalone indexable URLs (`/updates/<slug>.html`). | Retain the 3 existing drafts permanently unpublished. Add static SSR `#latestUpdates` + `/updates/` + `/updates/<slug>.html` pipeline cleanly separated from `#fieldUpdatesSection`. |
| **SEO / Sitemap / `llms.txt`** | `dist/sitemap.xml` includes 15 EN URLs (9 root + 6 insights) but omits `/zh/`, `/th/`, and `/updates/`. `llms.txt` cites `/insights.html` (which 301-redirects to `/insights/`). Meta descriptions on 6 root pages exceed 160 chars (171–207 chars). | Implement `scripts/finalize-seo.py` for clean `dist` sitemap/`llms.txt` generation; fix `/insights/` in `llms.txt`. |
| **Multilingual Coverage** | 54 localized shell/page HTMLs pass `check-locales.py`. Article index cards support `title_zh`/`title_th`, while article bodies are English-only (accurately labeled `EN 英文原稿` / `EN ต้นฉบับ`). | Add opt-in verified translation support (`reviewed: true`) backed by `content/glossary.json`; never auto-publish unreviewed machine translations. |
| **Telemetry & Attribution** | Consent-gated GA4 (`G-6PQ8Q9TQGJ`) active in Production only. `site.js` & `brochures.js` use `ANTHAI_TRACK`, but AI search referrals (`ai_referral`), `brochure_view`/`download`, and `content_cta_click` are not yet uniformly captured. Agent analytics credentials remain `UNKNOWN`. | Instrument non-PII `ai_referral`, `brochure_view`/`brochure_download`, and `content_cta_click` via `ANTHAI_TRACK`. Keep unavailable metrics strictly marked `UNKNOWN`. |

---

## 3. Four Business Units: Audience, Buyer Questions & Claim Guardrails

| Unit | Route Key & URL | Target Buyers | Core Buyer / Procurement Questions | Explicit "Not Claimed" Guardrails |
|---|---|---|---|---|
| **01 Testing & Engineering Services** | `engineering` -> `/testing.html` | Project owners, main contractors, piling contractors, structural consultants in Thailand | When is PIT sufficient vs CSL or SLT/PDA? What site access/records are required before mobilization? How are Thai statutory submissions coordinated? | Never claim accredited laboratory ownership unless explicitly documented; never promise regulatory sign-off guarantees; never claim PIT establishes bearing capacity. |
| **02 Steel Structures & Procurement** | `steel` -> `/steel-procurement.html` | Industrial factory owners, EPCM procurement managers, overseas buyers sourcing from China/Vietnam | Direct supply vs independent procurement agency: how do scopes differ? How to verify EN 10204 3.1 MTC heat traceability, AWS D1.1/ISO 5817 welds, and ASTM A123 galvanizing before shipment? | Never describe AN-THAI exclusively as a "broker" or "buyer-only agency" across the whole company (direct supply & independent procurement coexist); never claim AN-THAI owns partner fabrication mills. |
| **03 Cement & Mining Engineering** | `powder` -> `/cement-mining-equipment.html` | Cement plant operators, quarry/mining engineers, industrial plant upgrade teams | What process data (ore Bond Work Index, moisture, feed size, tph, power) is needed before selecting a VRM, ball mill, roller press, or crusher? How are EP vs EPC & brownfield retrofits scoped? | Never list `sinoma-hefei-mining-a4-en` until `published: true` is authorized (`OWNER_GATES #23`); never claim OEM factory ownership or EPC general-contractor licensing beyond verified Thai COE corporate license `3201/68`. |
| **04 Testing & Measurement Equipment** | `instruments` -> `/testing-instruments.html` | Geotechnical testing firms, university/QC labs, infrastructure contractors building in-house QA | How to match load cells, LVDTs, DAQ resolution, and dynamic/ultrasonic analyzers to ASTM D1143 / D5882 / D4945 / D6760 specs? What calibration documentation & setup training are included? | Never claim "authorized / sole distributor" for external brands; never invent equipment specifications, stock pricing, or delivery timelines. |

---

## 4. Dual Publishing Mechanisms: Articles vs. Updates

| Attribute | **Articles** (`content/insights/*.json` -> `/insights/<slug>.html`) | **Updates** (`content/updates.json` -> `/updates/<slug>.html` & `/updates/`) |
|---|---|---|
| **Cadence Target** | **Target: up to 1/day** (prioritize quality & buyer depth over hitting count) | **Ceiling: 2–3/day** of **strictly verifiable items only** (zero fabrication stop rule) |
| **Length & Depth** | 800–1,600+ words; answer-first opening (40–60 words), comparison tables/checklists, 3–5 FAQs, external primary standard citations | 100–250 words; concise factual briefing, 1 verified visual, 1 direct internal/evidence link, clean feed summary |
| **Visual Contract** | 1 distinct cover + $\ge 2/3/4$ inline body visuals per word-count tier (`build-insights.py`) | 1 verified image (`image`, `image_alt`, `image_provenance`) pointing to an existing local asset |
| **Allowed Topics** | Technical manuals, buyer RFQ checklists, pre-test/pre-shipment readiness guides, cross-code comparisons, anonymized/illustrative engineering guides | **Allowed types ONLY**: `article-release`, `brochure-release`, `technical-digest` (with cited standard/source), `standards-note` (dated code update), `capability-note` (traceable to `llms.txt`/`docs/owner`) |
| **Banned Topics** | Generic SEO filler, invented client projects, unverified specs | **Never publish** fabricated field mobilizations, client visits, or unverified test records (existing 3 drafts remain held) |
| **Schema & Indexing** | `Article` + `BreadcrumbList` + `FAQPage` JSON-LD, `sitemap.xml`, `llms.txt` | `NewsArticle`/`Article` + `BreadcrumbList` JSON-LD, `sitemap.xml`, `llms.txt` |

---

## 5. Content Rebalance & Image / Translation Policies

1. **Immediate Rebalance Rule**: Units 02 (`steel`), 03 (`powder`), and 04 (`instruments`) take priority in the 30-day calendar until each has at least **2 published Articles** and steady Update coverage.
2. **Image Authenticity Rule**:
   - **Strict ban on fake/synthetic product photographs** or generated scenes claiming to be AN-THAI jobsites, partner factories, or certified products.
   - Permitted visuals: (a) Verified real local photography with explicit attribution/license (`docs/STEEL_PAGE_PHOTO_SOURCES.md`, `assets/images/`); (b) Programmatically generated engineering schematics, process flows, and decision checklists clearly labeled `"Original engineering schematic diagram; illustrative reference."`
3. **Multilingual Policy (EN / ZH / TH)**:
   - Default publish language is **English** (preserving concise buyer readability and `EN 英文原稿` / `EN ต้นฉบับ` honesty badges on `/zh/insights/` and `/th/insights/`).
   - Full localized article/update routes (`/zh/.../<slug>.html`, `/th/.../<slug>.html`) emit **only** when `translations.<lang>.reviewed === true` with explicit `reviewed_by` and `reviewed_date` AND every matching technical term passes `content/glossary.json` lint checks.
4. **Future SourceRating Compatibility**:
   - `#fieldUpdatesSection` stays dedicated to the future `aiCustomerService === true` SourceRating live feed; static verified company Updates render in `#latestUpdates` and `/updates/` without leaking any SourceRating/chat UI.
