# Evidence Dossier — Bangkok & EEC Soft-Clay Data Center Ground Models & Proof-Load Sequencing

**Date:** 2026-12-06  
**Branch:** `content/dc-soft-clay-ground-model-20261206` (branched from `origin/main` @ `91afa04` V1.2.1)  
**Article Slug:** `data-center-bangkok-eec-soft-clay-ground-model-proof-load-sequencing`  
**Target Verticals:** `data-center`, `testing`, `instruments` (CTA route: `data-center` -> `/contact.html?type=data-center&ref=data-center#enquiry-form`)

## 1. Deduplication & Salvage Check
- Checked `origin/main` (`91afa04`, 10 live articles in `content/insights/`), live `https://an-thai.com/insights/` (HTTP 200), `docs/editorial/PUBLISHED_ARTICLES_LEDGER.md`, `D:\AgentWorkspaces\command-center\PUBLISHED_ARTICLES_LEDGER.md`, and open PRs (`#12, #13, #20, #23, #35, #37, #38, #44, #47, #48`):
  - `data-center-foundation-geotechnical-structural-steel-thailand-checklist` (2026-12-04) is a broad 3-pillar overview covering substructure, COE permits, and steel procurement.
  - PR #47 (`data-center-phased-expansion-live-hall-monitoring-guide`, Day 01, 2026-12-05) focuses on brownfield construction monitoring (vibration, inclinometers, piezometers, TARP) beside live Phase-I halls.
  - `static-load-vs-pda-thailand-pile-capacity` (2026-11-01) and `static-pile-load-test-slt-reaction-frame-anchor-pile-failure-reference-beam-distortion` (2026-11-27) address general SLT vs. PDA selection and high-tonnage reaction frames.
  - This Day 02 article specifically resolves **pre-piling subsurface modeling (co-located SPT + CPTu + 1D consolidation), fill-surcharge downdrag & utility corridor shear, and the 4-gate pre-production trial pile to proof-load sequencing** for soft-clay data center pads, with zero overlap.
  - PR #37 (`pit-shallow-impedance-shadowing`) and PR #38 (`pda-capwap-soil-damping-separation`) remain untouched for scheduled one-at-a-time salvage on Days 04 and 09; PR #44 remains unmerged (superseded by V1.2/V1.2.1).

## 2. Verified Standards Editions & Status (Checked 2026-12-06)
- `ASTM D1586/D1586M-18e01` (`https://store.astm.org/d1586_d1586m-18e01.html`): HTTP 200, **Active Standard** (*Standard Test Method for Standard Penetration Test (SPT) and Split-Barrel Sampling of Soils*).
- `ASTM D5778-20` (`https://store.astm.org/d5778-20.html`): HTTP 200, **Active Standard** (*Standard Test Method for Electronic Friction Cone and Piezocone Penetration Testing of Soils*).
- `ASTM D2435/D2435M-25` (`https://store.astm.org/d2435_d2435m-25.html`): HTTP 200, **Active Standard** (*Standard Test Methods for One-Dimensional Consolidation Properties of Soils Using Incremental Loading*).
- `ASTM D1143/D1143M-26` (`https://store.astm.org/d1143_d1143m-26.html`): HTTP 200, **Active Standard** (*Standard Test Methods for Deep Foundation Elements Under Static Axial Compressive Load*).
- `ASTM D8169/D8169M-26` (`https://store.astm.org/d8169_d8169m-26.html`): HTTP 200, **Active Standard** (*Standard Test Methods for Deep Foundation Elements Under Bi-Directional Static Axial Compressive Load*; explicitly framed as editorial methodology option typically furnished by specialist bi-directional testing contractors, noting jack placement and strain-gauge requirements to isolate lower-shaft vs. toe resistance).
- `ASTM D4945-26` (`https://store.astm.org/d4945-26.html`): HTTP 200, **Active Standard** (*Standard Test Method for High-Strain Dynamic Testing of Deep Foundations*; covers field force/velocity measurements only and excludes capacity analysis from its scope, with CAPWAP signal matching framed as separately specified engineering analysis calibrated against trial SLT to reduce non-conservative estimates).
- `ASTM D4633-16` (`https://store.astm.org/d4633-16.html`): HTTP 200, **Withdrawn 2025; no direct replacement** — explicitly disclosed in prose and link label; referenced alongside active `ISO 22476-3:2005/Amd 1:2011` for SPT hammer energy calibration.
- `ASTM D6760-16` (`https://store.astm.org/d6760-16.html`): HTTP 200, **Withdrawn 2025; no replacement** — explicitly qualified as contract-referenced historical practice.
- `ASTM D5882-16` (`https://store.astm.org/d5882-16.html`): HTTP 200, **Withdrawn 2025; no replacement** — explicitly qualified as contract-referenced historical practice.
- `ISO 22476-1:2022` (`https://www.iso.org/standard/75661.html`) and `ISO 22476-3:2005` + `Amd 1:2011` (`https://www.iso.org/standard/36247.html`): confirmed current via ISO catalog review during independent verification (`iso.org` returned HTTP 403 to automated headless fetch, so kept in prose rather than automated `links` scraper list).

## 3. Visual Assets & Provenance (100% Programmatic, Desktop + Dedicated 400px Mobile Redraws)
Generated via `scripts/generate_dc_ground_model_visuals.py` and visually inspected pixel-by-pixel for unobstructed labels, contrast, and mobile legibility:
1. Cover: `assets/images/insights/dc-soft-clay-ground-model-cover.webp` (`1200x670`)
2. Inline 1: `assets/images/insights/dc-soft-clay-differential-settlement-zones.webp` (`1100x680`) + mobile redraw `dc-soft-clay-differential-settlement-zones-mobile.webp` (`400x558`)
3. Inline 2: `assets/images/insights/dc-spt-vs-cptu-stratigraphic-resolution.webp` (`1100x680`) + mobile redraw `dc-spt-vs-cptu-stratigraphic-resolution-mobile.webp` (`400x572`)
4. Inline 3: `assets/images/insights/dc-prepiling-to-proof-load-sequence.webp` (`1100x680`) + mobile redraw `dc-prepiling-to-proof-load-sequence-mobile.webp` (`400x640`)
5. Inline 4: `assets/images/insights/dc-ground-model-permit-handover-checklist.webp` (`1100x680`) + mobile redraw `dc-ground-model-permit-handover-checklist-mobile.webp` (`400x541`)

## 4. Claim & Capability Boundaries
- Zero invented client case studies, zero synthetic facility photography, zero unverified settlement or test numbers presented as project records (utility-shear example explicitly labeled as an illustrative engineering scenario).
- Editorial research (e.g., `ASTM D8169/D8169M-26` bi-directional O-cell testing, `ASTM D2435/D2435M-25` laboratory consolidation) is explicitly distinguished from AN-THAI Engineering's verified commercial coordination scope.
- `COE 3201/68` explicitly identified as AN-THAI's corporate juristic engineering license; licensed engineer-of-record sign-off required for project design values.
