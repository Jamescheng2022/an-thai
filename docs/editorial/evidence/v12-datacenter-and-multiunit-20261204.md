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

## 2. Live-Verified Official External Engineering Standards (`store.astm.org` & `aws.org`, verified 2026-12-05)

All 12 cited ASTM & AWS standards were verified directly against `store.astm.org` and AWS Codes & Standards for HTTP status, current/withdrawn status, and latest active edition:

1. `https://store.astm.org/d1143_d1143m-26.html` — ASTM D1143/D1143M-26 (**Active Standard**, supersedes `-20`)
2. `https://store.astm.org/d4945-26.html` — ASTM D4945-26 (**Active Standard**, supersedes `-17`)
3. `https://store.astm.org/d5882-16.html` — ASTM D5882-16 (**Withdrawn 2025; no replacement listed** — qualified as historical/contract-referenced PIT practice across all pages, JSON-LD, articles, updates, glossary, and diagrams)
4. `https://store.astm.org/d6760-16.html` — ASTM D6760-16 (**Withdrawn 2025; no replacement listed** — qualified as historical/contract-referenced CSL practice across all pages, JSON-LD, articles, updates, glossary, and diagrams)
5. `https://store.astm.org/d1586_d1586m-18e01.html` — ASTM D1586/D1586M-18e01 (**Active Standard** SPT)
6. `https://store.astm.org/a0036_a0036m-19.html` — ASTM A36/A36M-19 (**Active Standard**)
7. `https://store.astm.org/a0572_a0572m-25.html` — ASTM A572/A572M-25 (**Active Standard**, supersedes `-21e01`)
8. `https://store.astm.org/a0123_a0123m-24.html` — ASTM A123/A123M-24 (**Active Standard**, supersedes `-17`)
9. `https://store.astm.org/f3125_f3125m-26.html` — ASTM F3125/F3125M-26 (**Active Standard**, supersedes `-22`)
10. `https://www.aws.org/standards-and-publications/` — AWS D1.1/D1.1M:2025-AMD1 (**25th ed., incorporating Amendment 1 in the February 2026 reprint**, supersedes `:2020`; retain base `:2025` where specified by contract)
11. `https://store.astm.org/c0150_c0150m-24.html` — ASTM C150/C150M-24 (**Active Standard**, supersedes `-22`)
12. `https://store.astm.org/c0204-26.html` — ASTM C204-26 (**Active Standard**, supersedes `-23`)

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
