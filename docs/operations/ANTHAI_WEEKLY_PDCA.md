# AN-THAI Weekly PDCA & B2B Replication Guide (`ANTHAI_WEEKLY_PDCA.md`)

- **Owner**: AN-THAI Operations Lead
- **Last Reviewed**: 2026-12-02
- **Alignment**: [COMMERCIAL_CONVERSION_LEDGER.md](D:/AgentWorkspaces/command-center/COMMERCIAL_CONVERSION_LEDGER.md) · [config/site-ops.json](../../config/site-ops.json)

---

## 1. Weekly PDCA Operating Cadence (Every Monday BKK Time)

1. **PLAN**: Set weekly unit balance target across Units 01–04, prioritize high-intent buyer questions and conversion friction fixes.
2. **DO**: Execute `ANTHAI_DAILY_OPERATION.md` across Articles, verifiable Updates, technical SEO/GEO, and compliant manual distribution prep.
3. **CHECK**: Pull real metrics from authorized sources ONLY (GA4, GSC, Resend/Enquiry inbox, Brochure telemetry). **Rule**: Never invent or extrapolate missing numbers—write `UNKNOWN`.
4. **ACT**: Adjust next week's editorial mix, CTA placement, and page snippets based strictly on business conversion signals (inquiries, quote quality, brochure engagement), not vanity article count.

---

## 2. Weekly PDCA Record — `2026-W49` (Baseline Launch Week: 2026-12-02)

### P — Plan
- Eliminate the Unit 02 (`steel`), Unit 03 (`powder`), and Unit 04 (`instruments`) zero-article gap.
- Launch standalone indexable static Updates (`/updates/` + `/updates/<slug>.html` + `#latestUpdates`) independent of SourceRating chat room.
- Upgrade SEO/GEO infrastructure (`finalize-seo.py` for full sitemap + `llms.txt` cleanup, `content/glossary.json`, non-PII `ai_referral` + `content_cta_click` telemetry).

### D — Do (Planned / In-Flight Deliverables)
- Delivered 5 operational system docs under `docs/operations/` + `config/site-ops.json` + `content/glossary.json`.
- Built static Updates generator (`scripts/build-updates.py`) and unified SEO finalizer (`scripts/finalize-seo.py`).
- Produced Batch 1: 2 flagship Articles (Unit 02 Steel RFQ & MTC Checklist; Unit 03 Cement/Mining Grinding Process Data RFQ Checklist) + 3 verified Updates (`UPD-202612-01..03`).

### C — Check (Verified Baseline Metrics)
| Metric | Source | Current Value | Status |
|---|---|---|---|
| Organic Impressions & Clicks | Google Search Console (`an-thai.com`) | `UNKNOWN` | Read-only credential pending (`OWNER_GATES #6`) |
| GA4 Sessions & Engaged Users | GA4 Property `560768888` (`G-6PQ8Q9TQGJ`) | `UNKNOWN` | Read-only credential pending (`OWNER_GATES #6`) |
| AI Search Referrals (`ai_referral`) | GA4 `ai_referral` event | `UNKNOWN` | Telemetry implemented in `site.js`; live collection pending deploy & GA4 readback |
| Brochure Views & Downloads (`brochure_view` / `download`) | GA4 / `brochures.js` | `UNKNOWN` | Hooks verified in `brochures.js`; live collection `UNKNOWN` |
| Contact Form & Direct Channel Clicks | GA4 / `/api/enquiry` | `UNKNOWN` | Mocked E2E verified; real `/api/enquiry` production Resend keys pending `OWNER_GATES #5` sync to Production |
| Real Qualified B2B Inquiries | Owner inbox (`info@an-thai.com`) | `UNKNOWN` | Pending Production telemetry & Owner feedback |
| Published Content Mix (Pre-Batch 1 -> Post-Batch 1) | Repo `content/insights/` & `content/updates.json` | 6 Unit 01 Articles -> +1 Unit 02, +1 Unit 03, +3 Verified Updates | Verified in local repository build |

### A — Act (Next Week Actions)
1. Publish Day 03 flagship Unit 04 (`instruments`) article so all 4 business units have active Insights coverage.
2. Confirm Owner review on `OWNER_GATES #5` (sync `RESEND_API_KEY` to Vercel Production) and `#6` (GSC/GA4 read-only access) so Week W50 PDCA replaces `UNKNOWN` with live conversion counts.
3. Track whether Unit 02 / Unit 03 RFQ checklist articles drive `content_cta_click` toward `/contact.html?route=02...` and `?route=03...`.

---

## 3. Weekly PDCA Reusable Template (Copy Weekly)

```markdown
## Weekly PDCA Record — YYYY-WNN (YYYY-MM-DD to YYYY-MM-DD)
### P — Plan
- Priority Business Units & Buyer Questions:
- Planned Conversion / UX Experiments (max 1–2):

### D — Do
- Articles Published (Slug, Unit, Date, Live URL):
- Updates Published (ID, Type, Unit, Date):
- Technical SEO/GEO Fixes Shipped:

### C — Check (Verified Sources Only; Missing = UNKNOWN)
- GSC Top Queries & Landing Pages: UNKNOWN
- GA4 Organic vs AI Search (`ai_referral`) Sessions: UNKNOWN
- Brochure (`brochure_view`/`download`) & CTA (`content_cta_click`) Rates: UNKNOWN
- Direct Channel Clicks (`whatsapp_click`, `email_click`, `phone_click`) & `rfq_submit_success`: UNKNOWN
- Real Qualified Inquiries & Quote Conversions: UNKNOWN
- Build / Automated Check Failures This Week:

### A — Act (Next Week Adjustments)
- Stop / Fix:
- Double Down On:
- Single Highest-Leverage Conversion Test:
```

---

## 4. Replicable Industrial B2B Website Operations Blueprint

To replicate this exact AI operations system onto another industrial B2B enterprise website (`<SITE>`):

1. **Duplicate Config Layer (Per-Site Only)**:
   - Create `config/site-ops.json` with `<SITE>`'s `baseUrl`, `ga4MeasurementId`, `units` (route keys, pages, brochure IDs, localized labels), `bannedClaimPatterns`, `aiReferralHosts`, and `glossaryPath`.
   - Create `content/glossary.json` with `<SITE>`'s domain-specific EN/local engineering terminology.
2. **Copy Reusable Engine Layer (Zero Site Hardcoding)**:
   - `scripts/build-insights.py`, `scripts/build-updates.py`, `scripts/finalize-seo.py`, `scripts/check-insights.py`, `scripts/check-updates.py`, `scripts/check-locales.py`, and telemetry block in `assets/js/site.js`.
3. **Instantiate 5 Operational Docs**:
   - Replace AN-THAI units, URLs, and credentials in `ANTHAI_*.md` -> `<SITE>_*.md` keeping the identical Strategy, 30-Day Calendar, Daily Stop-Rule SOP, SEO/GEO Gate, and PDCA Ledger structure.
4. **Enforce Shared Quality & Cost Controls**:
   - Tiered independent review (Tier A code/architecture + Tier B flagship content + Tier C deterministic low-token Update gates), strict zero-fabrication Update ceiling, and evidence-backed visuals.
