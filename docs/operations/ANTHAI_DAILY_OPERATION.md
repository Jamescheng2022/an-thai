# AN-THAI Daily Operations Runbook (`ANTHAI_DAILY_OPERATION.md`)

- **Owner**: Gemini Hydra High (Research, Production, Build & Checks)
- **Architectural & Quality Lead**: Claude Sonnet 5.5 (medium)
- **Last Reviewed**: 2026-12-02
- **Goal**: Deterministic, low-token daily execution for Articles (target $\le 1$/day) and Updates (ceiling 2–3/day of verifiable items), plus compliant distribution logging.

---

## 1. Mandatory Stop Rules (Read Before Starting)

1. **Zero Fabrication Stop Rule**: If no verifiable source, standard update, brochure release, article release, or capability evidence exists for an Update slot, **publish 0 Updates**. Never turn the 2–3/day ceiling into a quota.
2. **Draft Preservation Rule**: Never publish `UPD-202611-01`, `UPD-202611-02`, or `UPD-202611-03` (legacy unverified drafts).
3. **No Unreviewed Translations**: Never set `translations.<lang>.reviewed = true` unless human/qualified bilingual technical review has verified `content/glossary.json` terminology.
4. **Hard Holds Preserved**: Never auto-post LinkedIn/WeChat/LINE, never touch held PRs (#20/#23/#34/#35/#37/#38 or PACO/ROGE assets), never send unapproved client emails.

---

## 2. Numbered Daily SOP

### Step 1: Intake & Ledger Deduplication
1. Check `docs/operations/ANTHAI_EDITORIAL_CALENDAR.md` for today's target Unit (`testing`, `steel`, `powder`, `instruments`) and format (`Article` / `Update`).
2. Check `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` and `content/updates.json` to ensure zero slug, title, or topic overlap.
3. Verify external authorization status: confirm no `OWNER_GATES.md` hold blocks the planned material (e.g., `sinoma-hefei-mining-a4-en` remains unpublished).

### Step 2: Evidence & Primary Source Verification
1. For every standard clause, formula, or threshold cited, verify the exact URL (`https://...`), version, and scope against primary standards bodies (ASTM, ISO, EN, AWS, DFI, COE, DBD).
2. Confirm every factual claim complies with `config/site-ops.json` (`bannedClaimPatterns`) and `llms.txt` ("Important accuracy guidance").
3. Record exact `evidence` pointers (repo file path or verified HTTPS URL) for every Update and sidecar evidence for every Article.

### Step 3: Draft Content & Visual Assets
1. **Article (`content/insights/<slug>.json`)**:
   - Title $\le 70$–$100$ chars (SEO-focused, concise); `description` $\le 160$ chars (answer-first summary).
   - Opening paragraph gives a direct 40–60 word answer.
   - Include at least 1 actionable buyer/engineer checklist or structured decision matrix and 3–5 FAQ items.
   - **Visual Contract**: 1 distinct cover + $\ge 2/3/4$ distinct inline body visuals (`<=600` / `601–1200` / `>1200` words). Only use verified local photos (`docs/STEEL_PAGE_PHOTO_SOURCES.md` / `assets/images/`) or clean PIL schematics clearly labeled illustrative.
   - Set `cta_route` (`engineering`, `steel`, `powder`, `instruments`), `cta_label`, `cta_note`, `units`, plus accurate `title_zh`/`description_zh` and `title_th`/`description_th` using `content/glossary.json`.
2. **Update (`content/updates.json` item)**:
   - Fill `slug`, `status: "published"`, `verified: true`, `date` (today's date, never future), `type` (from `allowedUpdateTypes`), `unit`, `title`, `summary`, `body[]` (1–3 crisp factual paragraphs), `image`, `image_alt`, `image_provenance`, and `evidence`.
   - Use `data-track` attribution automatically rendered by `build-updates.py`.

### Step 4: Static Build & Deterministic Verification
Run all local build and validation gates from the repository root:
```powershell
node scripts/build-static.cjs
python scripts/check-site.py
python scripts/check-insights.py
python scripts/check-updates.py
python scripts/check-locales.py
node scripts/check-interactions.cjs
python tests/verify_playwright_e2e.py
```
Verify **0 failures**, zero CJK leakage on EN/TH non-exempt pages, zero horizontal overflow across 390/768/1024/1440px, and confirm `dist/sitemap.xml` + `dist/llms.txt` include the new URLs.

### Step 5: Risk-Tiered Independent Review (Token-Optimized)
| Tier | Change Type | Reviewer Gate |
|---|---|---|
| **Tier A (High Risk)** | Templates, JS/CSS, build/SEO scripts, schema or `check-locales.py` changes | **Codex (`gpt-6.2-sol` medium)** code audit + **Claude Sonnet 5.5 medium** UX/go-live acceptance |
| **Tier B (Standard Content)** | New flagship **Article** in `content/insights/*.json` + schematics | **Claude Sonnet 5.5 medium** (technical accuracy, claim boundaries, visual inspection, SEO/GEO readiness) |
| **Tier C (Low Risk)** | Verified **Update** citing already-approved published Articles/Brochures/Pages | Deterministic `build-updates.py` + `check-updates.py` claim/evidence/glossary gates + concise spot-check (no heavy multi-round delegation) |

### Step 6: Publish, Live Readback & Distribution Ledger
1. Commit and push to PR branch; once required review gates pass, follow authorized merge/deploy workflow (autonomous merge for approved routine content only per Rule 9; feature/code changes follow PR + acceptance gate).
2. Read back the **live production URLs** in a real browser (`https://an-thai.com/insights/<slug>.html`, `/updates/<slug>.html`, `/sitemap.xml`, `/llms.txt`) verifying actual rendered title, body, images, and working CTA—not HTTP 200 alone.
3. Update `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` and prepare manual LinkedIn/WeChat/LINE post copy in `D:\AgentWorkspaces\command-center\linkedin\YYYY-MM-DD.md` + `DELIVERED.md` marked **`待 Owner 手动发`** (never auto-post).
