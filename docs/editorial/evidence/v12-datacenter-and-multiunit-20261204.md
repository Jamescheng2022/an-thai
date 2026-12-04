# Evidence Dossier — AN-THAI V1.2 Data Center Vertical, Buyer Audit Remediation & Multi-Unit SEO

**Task ID:** `ANTHAI-WEB-V1.2-20261204`  
**Date:** 2026-12-04  
**Base Commit:** `bc8cbbb` (`origin/main`)  
**Worktree / Branch:** `D:\AgentWorkspaces\anthai-v1.2-datacenter-20261204` (`feat/anthai-v1.2-datacenter-20261204`)

## 1. Verified Company & Engineering Scope Grounding

- Legal entity & registration verified in `docs/owner/ANTHAI_COMPANY_CREDENTIALS.md`:
  - `AN-THAI Engineering Company Limited`
  - DBD Registration: `0105568029775` (registered 6 Feb 2025, capital THB 5,000,000, ISIC 71209)
  - Council of Engineers Thailand (COE) Juristic Practice License: `3201/68` (13 May 2025 – 12 May 2028)
- Direct contacts: `+66 90 292 1749`, `info@an-thai.com`, WhatsApp `https://wa.me/66902921749`, LINE `p0_XsfILmH`, WeChat `James2021`.
- No unverified clients, completed project names, pricing, synthetic facility/product photographs, or `OWNER_GATES #7` (PACO/ROGE) entities were included.
- Legacy unverified draft updates `UPD-202611-01..03` remain strictly `status: "draft"` / `verified: false` in `content/updates.json` and are excluded from `dist/` (`scripts/build-static.cjs` excludes `content/`).

## 2. Live-Verified External Engineering Standard URLs (HTTP 200)

All 12 cited ASTM & AWS standards were verified live returning HTTP `200 OK` on `2026-12-04`:

1. `https://store.astm.org/d1143_d1143m-20.html` — ASTM D1143/D1143M-20
2. `https://store.astm.org/d4945-17.html` — ASTM D4945-17 (PDA)
3. `https://store.astm.org/d5882-16.html` — ASTM D5882-16 (PIT)
4. `https://store.astm.org/d6760-16.html` — ASTM D6760-16 (CSL)
5. `https://store.astm.org/d1586_d1586m-18e01.html` — ASTM D1586/D1586M-18e01 (SPT)
6. `https://store.astm.org/a0036_a0036m-19.html` — ASTM A36/A36M-19
7. `https://store.astm.org/a0572_a0572m-21e01.html` — ASTM A572/A572M-21e01
8. `https://store.astm.org/a0123_a0123m-17.html` — ASTM A123/A123M-17 (HDG)
9. `https://store.astm.org/f3125_f3125m-22.html` — ASTM F3125/F3125M-22 (Structural Bolts)
10. `https://www.aws.org/standards-and-publications/` — AWS Standards & Publications (D1.1)
11. `https://store.astm.org/c0150_c0150m-22.html` — ASTM C150/C150M-22 (Portland Cement)
12. `https://store.astm.org/c0204-23.html` — ASTM C204-23 (Blaine Fineness)

## 3. Verified Published Brochures Referenced

- `anthai-testing-engineering-cn-en` (`published: true` in `assets/data/brochures.json`, `/brochures.html?doc=anthai-testing-engineering-cn-en`)
- `anthai-cement-mining-en` (`published: true` in `assets/data/brochures.json`, `/brochures.html?doc=anthai-cement-mining-en`)

## 4. Programmatic Engineering Visuals (Zero Synthetic Photos)

All 13 new WebPs generated via `scripts/generate_v12_visuals.py` are explicit programmatic engineering schematics (`AN-THAI ENGINEERING · ILLUSTRATIVE`), visually checked for legibility and zero overlap:

- `dc-thailand-delivery-architecture.webp` (`1200x670`)
- `dc-soft-clay-foundation-verification.webp` (`1100x680`)
- `dc-structural-steel-mep-racks-qa.webp` (`1100x680`)
- `steel-rfq-mtc-holdpoint-workflow.webp` (`1100x680`)
- `steel-mtc-grade-bolting-checklist.webp` (`1100x680`)
- `cement-mining-circuit-overview-schematic.webp` (`1200x670`)
- `cement-mining-grinding-rfq-inputs.webp` (`1100x680`)
- `grinding-mill-selection-comparison.webp` (`1100x680`)
- `grinding-dedusting-mcc-interface-diagram.webp` (`1100x680`)
- `ep-epc-interface-handover-gate.webp` (`1100x680`)
- `daq-sensor-calibration-architecture.webp` (`1200x670`)
- `slt-pda-csl-instrument-selection-matrix.webp` (`1100x680`)
- `instrument-calibration-handover-dossier.webp` (`1100x680`)
