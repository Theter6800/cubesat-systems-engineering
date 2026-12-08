# Phase 2 Completion Report — Functional Architecture & Trade-Off Studies

**Project:** ATMOS-3U (*Atmospheric & Thermal Monitoring Orbital System — 3U*)  
**Phase:** Phase 2 of 4  
**Scope Status:** Complete (No Phase 3+ FreeCAD or detailed budget artifacts started)  

---

## 1. Phase 2 Summary

Phase 2 translated the 38 baseline Phase 1 requirements into a traceable **functional decomposition**, **subsystem architecture**, **N2 & Interface Control Register**, **conceptual component catalog**, and **four quantitative trade-off studies** backed by orbital power and Friis RF link screening models.

---

## 2. Phase 2 Deliverables & Verification

| Deliverable | Status | Artifact |
| :--- | :--- | :--- |
| Functional Decomposition & FFBD | **Pass** | [functional_decomposition.csv](../architecture/functional_decomposition.csv) & [01_functional_architecture.md](../architecture/01_functional_architecture.md) (28 functions: 1 root, 7 L1, 20 L2) |
| Subsystem Architecture & Conceptual Components | **Pass** | [02_subsystem_architecture.md](../architecture/02_subsystem_architecture.md) & [conceptual_components.csv](../data/components/conceptual_components.csv) (13 conceptual representative hardware entries) |
| N2 Matrix & Interface Control Register | **Pass** | [n2_interface_matrix.csv](../data/interfaces/n2_interface_matrix.csv), [interface_control_register.csv](../data/interfaces/interface_control_register.csv) (18 interfaces), & [03_interface_control_document.md](../architecture/03_interface_control_document.md) |
| Quantitative Trade-Off Studies | **Pass** | [trade_studies.py](../src/trade_studies.py), [trade_study_scores.csv](../analysis/trade_study_scores.csv), & [trade_studies_summary.md](../analysis/trade_studies_summary.md) |
| Cross-Artifact Consistency Validator | **Pass** | [architecture_validator.py](../src/architecture_validator.py) (`is_valid: true`, 0 errors) |
| Automated Pytest Suite (Phase 1 + Phase 2) | **Pass** | 13/13 tests passing across [test_requirements.py](../tests/test_requirements.py) and [test_phase2_architecture.py](../tests/test_phase2_architecture.py) |

---

## 3. Baseline Conceptual Rollup vs. Phase 1 Bounds

- **Total Spacecraft Mass Rollup:** `3.73 kg` (`<= 4.00 kg` `SYS-002` target; `0.27 kg` / `6.75%` unallocated margin below target, `2.27 kg` below `6.00 kg` CDS Rev. 14.1 limit).
- **Total Occupied Volume:** `2.74 U` (`<= 3.00 U`, leaving `0.26 U` packaging/clearance reserve).
- **Payload Allocation (`PAY-002`):** `0.73 kg <= 0.80 kg` and `0.85 U <= 1.00 U`.
- **Orbital Power Screening (`EPS-001`):** Dual 3U deployable wings + body cells yield `11.19 W` OAP vs. `5.50 W` assumed nominal load (`+103.5%` conceptual margin), whereas body-mounted-only fails (`3.41 W`, `-38.1%`).
- **RF Link Screening (`COM-001`, `COM-002`):** UHF `9.6 kbps` yields `+12.45 dB` margin (`1.44 MB/day`); S-band `1.0 Mbps` yields `+8.01 dB` margin (`150.00 MB/day` at `20 min/day`) assuming a `3.0 m`-class (`34.0 dBi`) S-band ground station antenna.

---

## 4. Proposed Phase 3 Activities (Awaiting Approval)

1. Parametric **FreeCAD** 3U primary structure, deployer rail, internal stack, and nadir `30°` FOV assembly (`cad/`).
2. Detailed engineering budgets (`data/budgets/` & `src/budgets.py`): mass/CG/MOI, orbital power & battery DoD timeline, thermal hot/cold node balance, and full RF/data-volume budgets.
3. Structural stiffness/stress preliminary analytical sizing checks (`analysis/`) against `STR-002`–`STR-004`.
