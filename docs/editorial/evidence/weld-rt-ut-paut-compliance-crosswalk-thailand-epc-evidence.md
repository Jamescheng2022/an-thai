# Evidence — weld-rt-ut-paut-compliance-crosswalk-thailand-epc (2026-12-25)

Reader: Chinese EPC contractors, piping/steel subcontractors, QA/QC managers and plant owners building or expanding industrial facilities in Thailand and the EEC (Pillar 4 — testing compliance & code-route crosswalk).

Dedup check (2026-12-25): Checked `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` (17 An-Thai rows through 2026-12-22), live `https://an-thai.com/sitemap.xml` (18 Insight URLs), and open GitHub PRs (#12–#64, including candidate drafts #63 anchor-bolt handover and #64 concrete NDT instrument selection). No existing article or open PR covers weld RT vs UT/PAUT compliance, dual Thailand OAP licensing routes (§26 X-ray vs §19 sealed source), code-specific UT-for-RT rules, or Chinese GB/NB vs ASME/AWS/ISO weld NDT references.

Rotation rationale: Last 4 days (2026-12-21 to 2026-12-24) were 100% Pillars 1–3 (testing instruments, cement bag filter, anchor bolts, concrete NDT instruments). Today rotates to Pillar 4 (35% target frequency) and links directly to the live `/services/piping-weld-ndt/` and `/services/steel-weld-ndt/` hubs.

## Post-Review Revision Log (2026-12-25)
Applied all 6 findings from the single independent Codex (`gpt-6.2-sol`, effort `medium`) review of commit `747953d`:
1. **Blocker 1 fixed (B31.3 & vessel substitution routes):** Replaced blanket encoded-UT rule with route-specific citations: B31.3:2024 ¶341.4.1(b)(1) → RT (¶344.5) or UT (¶344.6), ¶344.6.2(a) amplitude-and-length vs ¶344.6.2(b) Appendix R; vessel example UW-51(a)(4) → UW-53(b) → Sec VIII Div. 2 §7.5.5; historic Code Case 2235 & B31 Case 181 labeled as historical context.
2. **Blocker 2 fixed (Dual OAP routes):** Split portable field X-ray generators (§26) from sealed-source gamma radiography (§19 radioactive-material licence, where the B.E. 2563 notification rule under §26/2 does not apply); added import/transport check and accurate B.E. 2563 categories in text, HP-3 and graphics.
3. **Major 3 fixed (B31.9 default & Chinese NB/T digital RT parts):** Identified B31.9:2025 ¶936.1 visual default unless design specifies otherwise; added NB/T 47013.11-2023 (digital/DR) and NB/T 47013.14-2023 (CR) alongside NB/T 47013.2-2015+XG1-2018 (film); renamed "Chinese equivalents" to "Chinese references".
4. **Major 4 fixed (HP-1 sampling & HP-4/5 conventional UT records):** Separated lot, selection rule, weld count and per-weld examined length in HP-1; added conventional UT written reports/indication records and conditional encoded backup in HP-4/5 and both hold-point graphics.
5. **Major 5 fixed (ISO 13588 scope & ISO 19285):** Qualified ISO 13588:2019 ≥ 6 mm as simple-geometry, full-penetration joints in low-alloy/fine-grained steels, labeled it as technique reference, and cited ISO 19285:2017 as an example companion acceptance-level standard.
6. **Minor 6 fixed (ZH feed metadata):** Updated ZH title/description to `ASME、AWS、ISO 与中国 GB/NB 标准对照` plus OAP dual-route licence and five handover hold points.

## Verified Sources (Checked 2026-12-25)

| Claim group | Exact source URL / citation | Verification note & limit |
|---|---|---|
| ASME B31.3:2024 (Process Piping), ¶341.4.1(b)(1), ¶344.5, ¶344.6.2(a)/(b), Appendix R | https://www.asme.org/codes-standards/find-codes-standards/b31-3-process-piping (HTTP 200, title: "Process Piping - ASME"); publicly accessible B31.3:2024 excerpts cited in independent review (`studylib.net/doc/27696061/asme-b31.3-2024`, `previewnorm.com/asme/ASME%20B31.3%202024.pdf#page=127`) | Full commercial code text not purchased |
| ASME BPVC Sec VIII Div. 1 UW-51(a)(4) → UW-53(b) → Div. 2 §7.5.5; historic Code Case 2235 & B31 Case 181 | PHMSA-hosted code comparison (`primis-meetings.phmsa.dot.gov/archive/004_d2__-_ORNL_TM-2017_66_Equivalency_Report_Mar-28-2017_.pdf#page=153`); note: ASME `find-codes-standards/bpvc-section-v-nondestructive-examination` returned soft-404 title so intentionally NOT linked | Full BPVC text not purchased |
| ASME B31.9:2025 (Building Services Piping), ¶936.1 visual default | https://www.asme.org/codes-standards/find-codes-standards/b31-9-building-services-piping (HTTP 200, title: "Building Services Piping - ASME"); B31.9:2025 §936 excerpt cited in review (`studylib.net/doc/28114287/asme-b31.9-2025`) | Full commercial code text not purchased |
| AWS D1.1/D1.1M:2025 Clause 8 (Table 8.1 VT, Cl. 8.12 RT, Cl. 8.13 UT Tables 8.2/8.3), Normative Annex H (PAUT 5–200 mm, excl. tubular T/Y/K) | https://www.aws.org/standards-and-publications/codes-and-standards/d1-1/ (existing verified reference in `content/expanded-services.json`; scripted urllib receives 403); edition confirmed against live repo insight mentioning `AWS D1.1/D1.1M:2025-AMD1` | Full code not purchased |
| ISO 13588:2019 (technique; ≥ 6 mm simple-geometry full-penetration low-alloy/fine-grained steels) & ISO 19285:2017 (PAUT acceptance levels) | ISO Online Browsing Platform / Store cited in review (`iso.org/obp/ui` ISO 13588:2019, `iso.org/standard/64266.html` ISO 19285:2017) + public catalogue metadata | Full standards not purchased |
| ISO 17636-1:2022, ISO 17636-2:2022, ISO 10675-1:2021, ISO 17640:2018, ISO 11666:2018, ISO 2400:2025, ISO 9712:2021, ASNT SNT-TC-1A:2024 | Public catalogue listings (iTeh / BSI / ANSI / Intertek Inform / Singapore Standards eShop) | Referenced by verified active edition; full standards not purchased |
| Chinese references: NB/T 47013.2-2015+XG1-2018 (film), NB/T 47013.11-2023 (digital/DR, eff. 2024-04-11), NB/T 47013.14-2023 (CR, eff. 2024-04-11), NB/T 47013.3-2023, NB/T 47013.15-2021, GB/T 3323.1/.2-2019, GB/T 11345-2023 | China SAMR register (`std.samr.gov.cn/search/stdPage?q=nbt47013`) & Chinese standards catalogue listings (`chinesestandard.net`, `chinastandards.org`, `codeofchina.com`) | Full texts not purchased; labeled "Chinese references" (not interchangeable drop-ins) |
| Thailand OAP — Nuclear Energy for Peace Act B.E. 2559 (2016) & (No. 2) B.E. 2562 (2019): §26 X-ray radiation generator vs §19 radioactive material (sealed-source gamma) | https://www.oap.go.th/regulation/radiation-generator/ (HTTP 200, Thai title verified); https://www.oap.go.th/regulation/radioactive-material/ (HTTP 200, Thai title verified); https://www.oap.go.th/wp-content/uploads/2024/08/UnofficialTranslation-NuclearEnergyForPeaceActAsAmended-19-9-24.pdf (HTTP 200 PDF); https://www.oap.go.th/wp-content/uploads/2022/12/Ministerial-Regulation-RadGensToBeNotified.pdf (HTTP 200 PDF) | Unofficial English translation & regulator pages; confirm project-specific licence & transport conditions with OAP |
| Internal AN-THAI links (all verified HTTP 200 with real titles on 2026-12-25) | `/services/piping-weld-ndt/`, `/services/steel-weld-ndt/`, `/th/services/`, `/testing.html`, `/testing-instruments.html`, `/steel-procurement.html`, `/contact.html`, `/th/contact.html`, ultrasonic NDT guide, structural steel RFQ guide | Live canonical pages |

Engineering/coordination judgement (not claimed as code clauses): five-gate handover Hold Points (HP-1 to HP-5), bilingual EN/TH/ZH document index suggestion, live-site shift coordination advice.

Capability boundary: AN-THAI Engineering Company Limited (Bangkok, Thailand; DBD 0105568029775, COE 3201/68) explicitly does NOT claim to hold an OAP radiation-generator or radioactive-material licence in its own name, operate an in-house ISO/IEC 17025 accredited NDT laboratory, or replace the project Engineer of Record / Authorized Inspector. Disambiguated from similarly named entities outside Thailand.

Images (all visually inspected on 2026-12-25 after final regeneration):
- Cover: `assets/images/engineering-services/piping-radiography-equipment.webp` (1280×876, Owner-supplied site photograph, already in `ASSET_MANIFEST.json`).
- Body photo 1: `assets/images/engineering-services/structural-steel-weld-inspection.webp` (1280×960, Owner-supplied site photograph, already in `ASSET_MANIFEST.json`).
- Body photo 2: `assets/images/engineering-services/piping-ultrasonic-field.webp` (1280×948, Owner-supplied site photograph, labeled honestly as general field reference outside Thailand, already in `ASSET_MANIFEST.json`).
- Original graphic 1 (desktop + mobile): `assets/images/insights/weld-rt-ut-paut-standards-matrix(-mobile).webp` (1200×982 / 720×936, non-photo).
- Original graphic 2 (desktop + mobile): `assets/images/insights/weld-ndt-thailand-holdpoints(-mobile).webp` (1200×570 / 720×1075, non-photo).

Release status: **CANDIDATE PR — DO NOT MERGE OR DEPLOY** (no current production publication approval). `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md` intentionally left unmodified until merge.

Known gap: Article body is English; Feed title & description are EN/ZH/TH (pure content PR leaves `scripts/build-insights.py` untouched to avoid conflicting with open draft PR #60).
