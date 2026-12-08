# System Requirements Document — ATMOS-3U

**Project:** ATMOS-3U (*Atmospheric & Thermal Monitoring Orbital System — 3U*)  
**Phase:** Phase 1 — Mission Definition and Requirements Engineering  
**Authoritative Dataset:** [system_requirements.csv](../data/requirements/system_requirements.csv)  
**Generated Traceability Matrix:** [preliminary_rtm.md](../reports/preliminary_rtm.md)  

---

## 1. Purpose and Engineering Philosophy

This document summarizes the **38 baseline requirements** governing the conceptual **ATMOS-3U** non-propulsive 3U CubeSat mission. Following **NASA/SP-2016-6105 Rev 2** and **ECSS-E-ST-10-06C** practices, requirements engineering is completed **before** FreeCAD mechanical packaging, component selection, or structural/thermal sizing so that:

1. Every physical dimension, mass target, electrical rail, and pointing requirement traces explicitly back to a mission objective (`OBJ-1` through `OBJ-4`) or a standard deployer boundary (**Cal Poly CDS Rev. 14.1**).
2. Conceptual design targets (e.g., `500 km` SSO, `<= 4.00 kg` target mass, `>= 90.0 Hz` stiffness, `±2.0°` pointing) are separated from fixed external references (`100.0 × 100.0 × 340.5 ± 0.3 mm`, `6.00 kg` CDS Rev. 14.1 mass ceiling, 30 min deployable / 45 min RF hold-off).
3. Every requirement carries a single primary verification method (`Analysis`, `Inspection`, `Demonstration`, or `Test`) and explicit acceptance criteria before design execution begins.

---

## 2. Requirements Schema and Validation Rules

Each row in [system_requirements.csv](../data/requirements/system_requirements.csv) enforces 12 mandatory fields:
- `requirement_id`, `parent_requirement_id`, `category`, `requirement_statement`, `rationale`, `source`, `priority`, `verification_method`, `acceptance_criteria`, `status`, `assumptions`, `owner_subsystem`

Programmatic checks implemented in [requirements_manager.py](../src/requirements_manager.py) verify:
- All 12 mandatory columns and field values are populated.
- All `requirement_id` values are unique.
- Every `parent_requirement_id` (other than `NONE` for root `MIS-*` requirements) resolves to an existing requirement ID.
- The parent-child dependency graph is strictly acyclic.
- All requirements specify a valid ECSS/NASA-aligned verification method (`Analysis`, `Inspection`, `Demonstration`, `Test`) and non-empty acceptance criteria.

---

## 3. Baseline Requirement Distribution

### 3.1 Counts by Category and Owner Subsystem

| Category | ID Prefix | Owner Subsystem | Count | Traceability Role |
| :--- | :--- | :--- | ---: | :--- |
| Mission | `MIS-001` – `MIS-004` | Mission | 4 | Root mission statements mapped to `OBJ-1`–`OBJ-4` |
| System | `SYS-001` – `SYS-004` | System | 4 | Top-level 3U envelope, mass, mode machine, non-propulsive constraint |
| Mechanical and Structural | `STR-001` – `STR-004` | Structure | 4 | Deployer rails, CG envelope, stiffness (`≥ 90 Hz`), MoS targets |
| Electrical Power | `EPS-001` – `EPS-004` | EPS | 4 | Orbital energy balance, battery DoD, regulated rails, ≥ 3 inhibits |
| Thermal | `THM-001` – `THM-003` | Thermal | 3 | Electronics bounds, Li-ion charge/discharge bounds, detector stability |
| Communication | `COM-001` – `COM-003` | Communication | 3 | UHF TT&C link, S-band payload downlink, 45 min RF / 30 min deploy hold-off |
| Onboard Computing | `OBC-001` – `OBC-003` | OBC | 3 | Watchdog/FDIR recovery, ≥ 4.0 GB storage, ≤ 100 ms time-tagging |
| Attitude Control | `ADCS-001` – `ADCS-004` | ADCS | 4 | B-dot detumble, ±2.0° nadir pointing, sun-safe mode, ±0.5° knowledge |
| Payload | `PAY-001` – `PAY-003` | Payload | 3 | Radiometry/env capture, ≤ 1.0 U / ≤ 0.80 kg / ≤ 3.0 W, ≥ 30° FOV cone |
| Integration | `INT-001` – `INT-003` | Integration | 3 | ≥ 2.0 mm wall clearance, GSE umbilical port, ICD & N2 matrix |
| Verification | `VER-001` – `VER-003` | Verification | 3 | 100% V&V mapping, automated RTM checks, conceptual AIV campaign plan |
| **Total** | | | **38** | **4 root + 34 derived requirements** |

### 3.2 Counts by Verification Method

| Verification Method | Count | Share |
| :--- | ---: | ---: |
| `Analysis` | 16 | 42.1% |
| `Inspection` | 12 | 31.6% |
| `Test` | 6 | 15.8% |
| `Demonstration` | 4 | 10.5% |
| **Total** | **38** | **100.0%** |

---

## 4. Requirement Hierarchy Overview

```text
OBJ-1..4 (Mission Objectives)
 └── MIS-001..004 (Root Mission Requirements)
      ├── SYS-001..004 (System-Level Constraints & Modes)
      │    ├── STR-001..004 (Structure & Mechanical Envelope)
      │    ├── INT-001..003 (Mechanical/Electrical Integration & ICD)
      │    ├── EPS-004 -> COM-003 (Inhibits & Post-Deployment Hold-Off)
      │    └── PAY-002 (Payload Resource Allocation)
      ├── EPS-001..003 -> THM-002, ADCS-003 (Power, Storage & Sun-Safe)
      ├── THM-001, THM-003 (Thermal Control)
      ├── COM-001..002 (RF Links)
      ├── OBC-001..003 (Avionics, Storage & Timing)
      ├── ADCS-001..004 (Detumble, Pointing & Attitude Knowledge)
      ├── PAY-001, PAY-003 (Payload Sensing & FOV Clearance)
      └── VER-001..003 (Verification Governance & AIV Readiness)
```

---

## 5. Distinction Between Reference Limits and Conceptual Assumptions

- **Reference Standards (Fixed External Constraints):**
  - `SYS-001`, `STR-001`, `EPS-004`, `COM-003`: Envelope `100.0 × 100.0 × 340.5 ± 0.3 mm`, `≤ 6.5 mm` normal protrusion, `6.00 kg` max 3U mass ceiling, `≥ 3` independent inhibits, `≥ 30 min` deployable hold-off, and `≥ 45 min` RF inhibit sourced from **Cal Poly CDS Rev. 14.1**.
- **Conceptual Design Targets (Assumptions Subject to Phase 2–3 Trade Studies):**
  - `SYS-002` (`≤ 4.00 kg` conservative target), `STR-002` (`±20 mm` X/Y, `±70 mm` Z CG target), `STR-003` (`≥ 90 Hz` first mode), `STR-004` (MoS targets under conceptual GSFC-STD-7000B envelope), `EPS-001`/`002` (0.38 eclipse, 15% margin, 30%/50% DoD), `THM-001`–`003`, `COM-001`/`002` (`6.0 dB` link margin), `OBC-001`–`003`, `ADCS-001`–`004`, and `PAY-002`/`003`.

No flight qualification, proprietary component datasheet performance, or experimental test results are claimed in Phase 1.
