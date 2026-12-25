# Evidence — weld-rt-ut-paut-compliance-crosswalk-thailand-epc (2026-12-25)

Reader: Chinese EPC contractors, piping/steel subcontractors, QA/QC managers and plant owners building or expanding industrial facilities in Thailand and the EEC (Pillar 4 — testing compliance & China–Thailand standards crosswalk).

Dedup check (2026-12-25): Checked `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` (17 An-Thai rows through 2026-12-22), live `https://an-thai.com/sitemap.xml` (18 Insight URLs), and open GitHub PRs (#12–#64, including candidate drafts #63 anchor-bolt handover and #64 concrete NDT instrument selection). No existing article or open PR covers weld RT vs UT/PAUT compliance, Thailand OAP radiography licensing, UT-for-RT substitution conditions, or Chinese GB/NB vs ASME/AWS/ISO weld NDT standards crosswalk.

Rotation rationale: Last 4 days (2026-12-21 to 2026-12-24) were 100% Pillars 1–3 (testing instruments, cement bag filter, anchor bolts, concrete NDT instruments). Today rotates to Pillar 4 (35% target frequency) and links directly to the newly published `/services/piping-weld-ndt/` and `/services/steel-weld-ndt/` hubs.

| Claim group | Source checked 2026-12-25 | Scope / Limit |
|---|---|---|
| ASME B31.3:2024 (Process Piping, biennial cycle) | https://www.asme.org/codes-standards/find-codes-standards/b31-3-process-piping (HTTP 200, title: "Process Piping - ASME") + search verification | Catalogue page & search summary; full code not purchased |
| ASME B31.9:2025 (Building Services Piping, published Sep 2025) | https://www.asme.org/codes-standards/find-codes-standards/b31-9-building-services-piping (HTTP 200, title: "Building Services Piping - ASME") + search verification | Catalogue page & search summary; full code not purchased |
| ASME BPVC Section V (2025 Ed., published Jul 2025): Art. 2 (RT), Art. 4 (UT/PAUT); substitution lives in construction codes (e.g. Sec VIII Div. 1 UW-51(a)(4) / historic Code Case 2235) | Search verification across ASME / National Board / technical references (note: `find-codes-standards/bpvc-section-v-nondestructive-examination` returned soft-404 title so intentionally NOT linked) | Full code not purchased |
| AWS D1.1/D1.1M:2025 Clause 8 (Table 8.1 VT, Cl. 8.12 RT, Cl. 8.13 UT Tables 8.2/8.3), Normative Annex H (PAUT 5–200 mm, excl. tubular T/Y/K) | https://www.aws.org/standards-and-publications/codes-and-standards/d1-1/ (existing verified reference in `content/expanded-services.json`; scripted urllib receives 403) + search verification | Full code not purchased |
| ISO 17636-1:2022, ISO 17636-2:2022, ISO 10675-1:2021, ISO 17640:2018, ISO 11666:2018, ISO 2400:2025, ISO 13588:2019, ISO 9712:2021 | Verified active editions via search index / standards bodies (catalogue listings); full standards not purchased | Referenced by exact edition in text & matrix graphic; unverified ISO ID URLs intentionally omitted |
| ASNT SNT-TC-1A:2024 | Verified latest edition via search (Intertek Inform / ASNT listings) | Full document not purchased |
| Chinese standards: NB/T 47013.2-2015 (+XG1-2018), NB/T 47013.3-2023, NB/T 47013.15-2021, GB/T 3323.1/.2-2019, GB/T 11345-2023 | Verified active editions via search across chinesestandard / chinastandards listings | Full texts not purchased |
| Thailand OAP Nuclear Energy for Peace Act B.E. 2559 (2016) & (No. 2) B.E. 2562 (2019), Sec. 26 radiation generator licensing, B.E. 2563 (2020) exemption rule (low-risk enclosed gauges only, NOT portable radiography), RSO requirement | https://www.oap.go.th/regulation/radiation-generator/ (HTTP 200, real Thai title verified) and https://www.oap.go.th/ (HTTP 200, real title verified) + search verification | Legal compliance depends on project-specific device and OAP determination |
| Internal AN-THAI links (all verified HTTP 200 with real titles on 2026-12-25) | `/services/piping-weld-ndt/`, `/services/steel-weld-ndt/`, `/th/services/`, `/testing.html`, `/testing-instruments.html`, `/steel-procurement.html`, `/contact.html`, `/th/contact.html`, ultrasonic NDT guide, structural steel RFQ guide | Live canonical pages |

Engineering/coordination judgement (not claimed as code clauses): five-gate handover Hold Points (HP-1 to HP-5), bilingual EN/TH/ZH document index suggestion, live-site shift coordination advice.

Capability boundary: AN-THAI Engineering Company Limited (Bangkok, Thailand; DBD 0105568029775, COE 3201/68) explicitly does NOT claim to hold an OAP radiation-generator license in its own name, operate an in-house ISO/IEC 17025 accredited NDT laboratory, or replace the project Engineer of Record / Authorized Inspector. Disambiguated from similarly named entities outside Thailand.

Images (all visually inspected on 2026-12-25):
- Cover: `assets/images/engineering-services/piping-radiography-equipment.webp` (1280×876, Owner-supplied site photograph, already in `ASSET_MANIFEST.json`).
- Body photo 1: `assets/images/engineering-services/structural-steel-weld-inspection.webp` (1280×960, Owner-supplied site photograph, already in `ASSET_MANIFEST.json`).
- Body photo 2: `assets/images/engineering-services/piping-ultrasonic-field.webp` (1280×948, Owner-supplied site photograph, labeled honestly as general field reference outside Thailand, already in `ASSET_MANIFEST.json`).
- Original graphic 1 (desktop + mobile): `assets/images/insights/weld-rt-ut-paut-standards-matrix(-mobile).webp` (1200×907 / 720×888, non-photo).
- Original graphic 2 (desktop + mobile): `assets/images/insights/weld-ndt-thailand-holdpoints(-mobile).webp` (1200×558 / 720×1066, non-photo).

Release status: **CANDIDATE PR — DO NOT MERGE OR DEPLOY** (no current production publication approval). `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` intentionally left unmodified until merge.

Known gap: Article body is English; Feed title & description are EN/ZH/TH (pure content PR leaves `scripts/build-insights.py` untouched to avoid conflicting with open draft PR #60).
