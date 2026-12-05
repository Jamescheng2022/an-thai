# Evidence Dossier — Phased Data Center Expansion Live-Hall Monitoring Guide

**Date:** 2026-12-05  
**Branch:** `content/dc-live-campus-monitoring-20261205` (branched from `origin/main` @ `91afa04`)  
**Article Slug:** `data-center-phased-expansion-live-hall-monitoring-guide`  
**Target Verticals:** `data-center`, `testing`, `instruments` (CTA route: `data-center` -> `/contact.html?type=data-center&ref=data-center#enquiry-form`)

## 1. Deduplication & Salvage Check
- Checked `origin/main` (`91afa04`, 10 live articles in `content/insights/`), live `https://an-thai.com/sitemap.xml`, `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md`, `D:\AgentWorkspaces\command-center\PUBLISHED_ARTICLES_LEDGER.md`, and open PRs (`#12, #13, #20, #23, #35, #37, #38, #44`):
  - `data-center-foundation-geotechnical-structural-steel-thailand-checklist` (2026-12-04) is a broad 3-pillar overview mentioning monitoring in one paragraph; this new article is a dedicated deep technical guide on brownfield vibration, inclinometer, piezometer, settlement baselines, and TARP escalation with zero overlap.
  - PR #37 (`low-strain-pit-shallow-bulbing-impedance-shadowing-defect-guide`) and PR #38 (`high-strain-pda-capwap-soil-damping-static-resistance-separation`) are Unit 01 PIT/PDA articles queued for individual salvage on Days 04 and 09 in the revised 30-day plan (`V1.2_30_DAY_CONTENT_PLAN_20261205.md`).
  - PR #44 (`feat/anthai-ops-upgrade-v1-20261202`) is superseded by V1.2/V1.2.1 (`91afa04`) and left unmerged.

## 2. Verified Standards Editions & Status (Checked 2026-12-05)
- `ASTM D6230-21e01` (`https://store.astm.org/d6230-21e01.html`): HTTP 200, **Active Standard** (*Standard Practices for Monitoring Earth or Structural Movement Using Inclinometers*).
- `ASTM D5778-20` (`https://store.astm.org/d5778-20.html`): HTTP 200, **Active Standard** (*Electronic Friction Cone and Piezocone Penetration Testing of Soils*; equilibrated dissipation readings or dedicated piezometers required for static aquifer head).
- `ASTM D1586/D1586M-18e01` (`https://store.astm.org/d1586_d1586m-18e01.html`): HTTP 200, **Active Standard** (*Standard Penetration Test (SPT) and Split-Barrel Sampling of Soils*).
- `ASTM D1143/D1143M-26` (`https://store.astm.org/d1143_d1143m-26.html`): HTTP 200, **Active Standard** (*Deep Foundation Elements Under Static Axial Compressive Load*).
- `ASTM D4945-26` (`https://store.astm.org/d4945-26.html`): HTTP 200, **Active Standard** (*High-Strain Dynamic Testing of Deep Foundations*; indirectly derives mobilized static resistance via signal matching, and impact testing must be covered by the live-hall vibration plan).
- `ASTM D6760-16` (`https://store.astm.org/d6760-16.html`): HTTP 200, **Withdrawn 2025; no replacement** — explicitly qualified in prose and link label as contract-referenced historical practice.
- `ASTM D5882-16` (`https://store.astm.org/d5882-16.html`): HTTP 200, **Withdrawn 2025; no replacement** — explicitly qualified in prose and link label as contract-referenced historical practice.
- `ISO 4866:2010` (`https://www.iso.org/standard/38967.html`): current measurement & structural response evaluation guidance (does not prescribe numerical damage thresholds itself).
- `DIN 4150-3:2016-12` (`https://www.dinmedia.de/en/standard/din-4150-3/263638148`): current structural PPV/frequency guideline limits (distinguished clearly from tighter OEM live-IT operational limits).
- `ISO 18674-3:2017` (`https://www.iso.org/standard/69207.html`, incl. Amd 1:2020 `https://www.iso.org/standard/78218.html`) and `ISO 18674-4:2020`: current inclinometer & piezometer monitoring standards.

## 3. Visual Assets & Provenance (100% Programmatic, Desktop + Dedicated 400px Mobile Redraws)
Generated via `scripts/generate_dc_monitoring_visuals.py` and visually inspected pixel-by-pixel for contrast, alignment, and mobile legibility:
1. Cover: `assets/images/insights/dc-live-campus-monitoring-cover.webp` (`1200x670`)
2. Inline 1: `assets/images/insights/dc-brownfield-instrumentation-layout.webp` (`1100x680`) + mobile redraw `dc-brownfield-instrumentation-layout-mobile.webp` (`400x532`)
3. Inline 2: `assets/images/insights/dc-vibration-ppv-vs-equipment-thresholds.webp` (`1100x680`) + mobile redraw `dc-vibration-ppv-vs-equipment-thresholds-mobile.webp` (`400x507`)
4. Inline 3: `assets/images/insights/dc-soft-clay-inclinometer-piezometer-coupling.webp` (`1100x680`) + mobile redraw `dc-soft-clay-inclinometer-piezometer-coupling-mobile.webp` (`400x547`)
5. Inline 4: `assets/images/insights/dc-monitoring-trigger-action-escalation-matrix.webp` (`1100x680`) + mobile redraw `dc-monitoring-trigger-action-escalation-matrix-mobile.webp` (`400x564`)

## 4. Claim & Capability Boundaries
- Zero invented case studies, zero synthetic facility photos, zero fabricated PPV/settlement thresholds presented as universal standards, zero unverified client or certification claims.
- Red-tier TARP halts triggering piling/excavation while keeping dewatering/pressure-relief controls under the project geotechnical engineer's approved emergency stability procedure.
- `COE 3201/68` explicitly identified as AN-THAI's corporate engineering license rather than a statutory regulation or review process.
