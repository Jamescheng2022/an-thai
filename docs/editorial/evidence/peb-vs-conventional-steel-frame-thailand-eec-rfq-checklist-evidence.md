# Evidence — peb-vs-conventional-steel-frame-thailand-eec-rfq-checklist (2026-12-26)

Reader: Thailand & EEC factory owners, industrial developers, purchasing managers and EPC engineers comparing pre-engineered metal buildings (PEB) against conventional hot-rolled / truss steel frames before issuing an RFQ (Pillar 1 — structural steel engineering & trade).

Dedup check (2026-12-26): Checked `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` (17 An-Thai rows through 2026-12-22), live `https://an-thai.com/insights/` (18 Insight URLs), open GitHub PRs (#12–#65, including candidate drafts #63 anchor-bolt handover, #64 concrete NDT instruments, #65 weld RT vs UT/PAUT compliance), and unmerged branch `content/steel-cross-code-mill-substitution-20261207` (CEV/Charpy/Z-quality/thickness derating). No existing article, open PR or branch covers PEB vs conventional hot-rolled steel frame selection, Thailand DPT 1311-50/1301-61 design-basis lock, EOT crane duty vs tapered portals, rooftop solar PV collateral loads, ISO 12944-2/-5 coastal EEC comparison, and five-gate RFQ equalization.

Rotation rationale: Dec 21–25 covered Pillar 3 (Dec 21, Dec 24), Pillar 2 (Dec 22), Pillar 1 candidate (Dec 23 anchor bolts), and Pillar 4 candidate (Dec 25 weld NDT). Selecting Pillar 1 today keeps high-priority Pillars 1–3 at ~83% across Dec 21–26 and expands Pillar 1's thin published catalog (only 2 published Pillar 1 articles currently live on `an-thai.com`).

## Verified Sources (Checked 2026-12-26)

| Claim group | Exact source URL / citation | Verification note & limit |
|---|---|---|
| MBMA Metal Building Systems Manual, 2024 Edition (conforms to 2024 IBC & ASCE 7-22; scope, order documents, tolerances, new appendices) | https://mbma.com/ (HTTP 200, title: "Home \| MBMA"); 2024 edition summary verified via search results on `mbma.com` and `metalconstructionnews.com` | Full commercial manual not purchased; linked to verified HTTP 200 MBMA homepage |
| ANSI/AISC 360-22 (*Specification for Structural Steel Buildings*) | `aisc.org/2022spec` (scripted HTTP 403 bot-block; edition confirmed via web search snippets from `aisc.org`) | Full code not purchased; intentionally not hotlinked in article body to avoid 403 |
| AISC Design Guide 7: *Industrial Building Design*, 3rd Edition (2019; references 2016 AISC Spec & 15th Ed. Manual) | Web search snippets from `aisc.org` (`Design-Guide-7-Industrial-Building-Design-Third-Edition` returns scripted HTTP 403) | Explicitly noted as aligned with 2016 Spec / 15th Ed. Manual; not hotlinked |
| ANSI/SDI AISI S100-24 (latest cold-formed steel edition under SDI stewardship) vs AISI S100-16 (Reaffirmed 2020) w/ S2-20 (widely referenced in model codes e.g. 2024 IBC) | Web search snippets from `sdi.org` (403 bot-block), `cfsrc.org`, `calcsteel.com` | Full standard not purchased |
| Thailand DPT 1311-50 (มยผ. 1311-50, B.E. 2550 / 2007) wind load & DPT 1301/1302-61 (incl. B.E. 2564 / 2021 revision) seismic design | `https://www.dpt.go.th/` (HTTP 200, empty HTML title via urllib) + Thai DPT/industry summaries via web search | Deliberately avoids hardcoding one district wind speed for all of Rayong/Chonburi; directs buyers to Thai-licensed EoR confirmation against Appendix A |
| TIS 1227-2558 (2015) hot-rolled sections (SS400/SS490/SS540, SM400/SM490/SM520/SM570) & TIS 1228-2561 (2018) cold-formed sections (≤ 6.0 mm; SSCS330/400/490/540) | Web search snippets from `tisi.go.th` (urllib TLS CA error on local Windows trust store) | Full Thai standards not purchased; not hotlinked |
| EN 1993-1-1:2022 (2nd-gen Eurocode 3 steel buildings) & EN 1993-6:2026 (replacing EN 1993-6:2007 during coexistence through March 2028) | Web search snippets from `iteh.ai`, `bsigroup.com`, `thenbs.com`, `standard.no` | Full standards not purchased |
| CMAA Specification No. 70-2025 (latest edition for top-running multiple-girder EOT cranes, succeeding No. 70-2020) | Web search snippet from `overheadlifting.org` | Full specification not purchased |
| ISO 12944-2:2017 (atmospheric corrosivity first-year unprotected low-carbon steel loss: C3 >25–50, C4 >50–80, C5 >80–200, CX >200–700 µm/yr) & ISO 12944-5:2019 (paint systems; CX/Im4 in Part 9) | Web search snippets from `iteh.ai`, `iso.org` (403 bot-block), `steelconstruction.info`, `ertas.construction` | Explicitly states first-year rates are classification benchmarks, not linear multi-year projections |
| Internal AN-THAI links (all verified HTTP 200 with real titles on 2026-12-26) | `/steel-procurement.html`, `/th/services/`, `/testing.html`, `/contact.html`, `/th/contact.html`, `/insights/structural-steel-rfq-boq-mill-certificate-buyer-checklist.html`, `/insights/hot-dip-galvanized-steelwork-design-review-before-fabrication.html` | Note: `/services.html` redirects to `/testing.html`, so article links directly to `/testing.html` |

Engineering/coordination judgement (not claimed as code clauses): five-gate RFQ equalization workflow (HP-1 to HP-5), practical comparison guidance on PEB vs conventional framing, and collateral-load/modification risk framing.

Capability boundary: AN-THAI Engineering Company Limited (Bangkok, Thailand; DBD 0105568029775, COE 3201/68) coordinates structural steel sourcing and engineering interfaces with qualified fabricating mills, coating applicators and executing testing bodies. It does NOT claim in-house ownership of third-party fabrication plants, coating lines or ISO/IEC 17025 accredited laboratories, nor does it replace the Thai-licensed Engineer of Record. Disambiguated from similarly named entities outside Thailand.

## Visuals & Provenance (all visually inspected on 2026-12-26)

- Cover: `assets/images/steel/steel-hero-photo.webp` (1440×960, 155,918 B, Declan Sun, Unsplash License — already registered in `ASSET_MANIFEST.json`).
- Body photo 1: `assets/images/steel/steel-warehouse.webp` (900×1219, 111,940 B, Declan Sun, Unsplash License — documented in `docs/STEEL_PAGE_PHOTO_SOURCES.md` and added to `ASSET_MANIFEST.json`).
- Body photo 2: `assets/images/steel/steel-truss.webp` (850×637, 47,158 B, Neon Wang, Unsplash License — documented in `docs/STEEL_PAGE_PHOTO_SOURCES.md` and added to `ASSET_MANIFEST.json`).
- Original graphic 1 (desktop + mobile): `assets/images/insights/peb-vs-conventional-steel-frame-matrix.webp` (1200×836, 125,358 B) & `-mobile.webp` (720×1788, 121,210 B), non-photo engineering reference graphic, SHA-256 registered in `ASSET_MANIFEST.json`.
- Original graphic 2 (desktop + mobile): `assets/images/insights/thailand-steel-rfq-holdpoints.webp` (1200×540, 69,896 B) & `-mobile.webp` (720×1020, 61,440 B), non-photo workflow diagram, SHA-256 registered in `ASSET_MANIFEST.json`.

Note: Existing AI-generated steel visuals in `assets/images/steel/` (`steel-peb.webp`, `steel-heavy.webp`, etc.) were intentionally **NOT** used, complying with the strict authentic-media / non-synthetic-photo rule.

Release status: **CANDIDATE PR — DO NOT MERGE OR DEPLOY** (old auto-publish authority withdrawn; no current production publication approval). `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` intentionally left unmodified until merge.

Known gap: Article body is English; feed title & description are EN/ZH/TH (pure content PR leaves `scripts/build-insights.py` untouched to avoid conflicting with open draft PR #60).
