# ATMOS-3U — CubeSat Systems Engineering & Subsystem Integration

[![ATMOS-3U CI](https://github.com/Theter6800/cubesat-systems-engineering/actions/workflows/ci.yml/badge.svg)](https://github.com/Theter6800/cubesat-systems-engineering/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An end-to-end conceptual spacecraft systems engineering portfolio for **ATMOS-3U** (*Atmospheric & Thermal Monitoring Orbital System — 3U*), a representative non-propulsive 3U CubeSat in a conceptual 500 km Sun-Synchronous LEO. Built to demonstrate requirements engineering, trade-off analysis, parametric FreeCAD 3D mechanical packaging, coupled engineering budgets, FMEA/risk mitigation, AIV planning, and interactive visualization.

> **Conceptual Engineering Disclaimer:** This is an independent **conceptual educational engineering study**, not a flight-qualified spacecraft. No fabricated hardware test measurements, proprietary vendor claims, or formal agency compliance claims are made. All conceptual assumptions and standard references are explicitly labeled.

---

## Key Engineering Results Summary

| Discipline | Metric / Requirement | Baseline Result | Target / Reference Limit | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Requirements & SE** | Baseline Requirements (`MIS-004`, `VER-001`–`002`) | **38 requirements** (`100%` V&V mapped, `0` errors) | 30–40 testable requirements, acyclic RTM | **Pass** |
| **Mechanical Envelope** | FreeCAD 3U Outer Rails (`SYS-001`, `CDS Rev. 14.1`) | **`100.0 × 100.0 × 340.5 mm`**, **`4.5 mm`** wing protrusion | `100.0 × 100.0 × 340.5 ± 0.3 mm`, `≤ 6.5 mm` | **Pass** |
| **Packaging & FOV** | Wall Clearance & Optical Cone (`INT-001`, `PAY-003`) | **`7.0 mm`** wall clearance, **`0.0 mm³`** FOV intrusion | `≥ 2.0 mm` clearance, unobstructed `30°` cone | **Pass** |
| **Mass & CG** | Total Mass & CG Offset (`SYS-002`, `STR-002`) | **`3.73 kg`**, **`ΔZ = +0.07 mm`** (`ΔX = ΔY = 0.0 mm`) | `≤ 4.00 kg` target (`6.00 kg` CDS cap), `±20 / ±70 mm` | **Pass** |
| **Orbital Power & DoD** | OAP Margin & Battery DoD (`EPS-001`, `EPS-002`) | **`+81.0%`** (`11.19 W` vs `6.18 W`), **`7.7%`** nom DoD | `≥ +15%` OAP margin, `≤ 30%` nominal DoD (`≤ 50%` peak) | **Pass** |
| **Transient Thermal** | Hot/Cold Cyclic Balance (`THM-001`–`THM-003`) | Bus **`-14.6` to `+42.1 °C`**, Batt **`+3.4` to `+37.7 °C`** | Bus `[-20, +60] °C`, Batt `[0, +45] °C`, drift `≤ 1.0 °C/min` (`0.44`) | **Pass** |
| **RF Link & Storage** | UHF / S-Band Margins & Buffer (`COM-001`–`002`, `OBC-002`) | UHF **`+12.45 dB`**, S-Band **`+8.01 dB`** (`20%` daily cap) | `≥ 6.0 dB` margin (`10°` elev), `≤ 70%` 7-day `4 GB` fill (`5.13%`) | **Pass** |
| **Structural Sizing** | Stowed Mode & Miles 3σ MoS (`STR-003`, `STR-004`) | **`f₁ = 853.7 Hz`**, **`MoS_y = 10.36`**, **`MoS_u = 10.53`** | `≥ 90.0 Hz`, `MoS_y ≥ 0.25`, `MoS_u ≥ 0.35` | **Pass** |
| **Risk & Verification** | Risk Mitigation & Automated Tests (`RSK`, `Pytest`) | **`0` High** post-mitigation risks (down from `2`), **`20/20` Pytest** | All High risks mitigated; automated CI checks passing | **Pass** |

---

## System Architecture Diagram

```mermaid
flowchart LR
    LV["3U Deployer / LV Interface<br/>(Rails, 3 Inhibits, Hold-off)"] <-->|"M+E (IF-001, IF-002)"| STR["Primary Structure<br/>(Al 7075-T6 Frame & Rails)"]
    GSE["External GSE Umbilical<br/>(Charge & Checkout)"] <-->|"E+D (IF-016)"| INT["Integration & Harness<br/>(PC104 Stack & Port)"]
    STR --- INT

    EPS["EPS (Dual 3U Wings +<br/>45 Wh Li-Ion + PDU)"] -->|"3.3 V / 5.0 V (IF-005..008)"| OBC["OBC + 4 GB NVM<br/>(Mode / FDIR / Watchdog)"]
    EPS -->|"5.0 V (IF-006)"| ADCS["3-Axis ADCS<br/>(RW + MTQ + Sun/Mag/IMU)"]
    EPS -->|"3.3 V / 5.0 V + RF Inhibit"| COM["Comms<br/>(UHF TT&C + S-Band TX)"]
    EPS -->|"Switched Rails"| PAY["Payload: NMTR-SES<br/>(Nadir Thermal Radiometer)"]

    THM["Thermal Control<br/>(ε=0.70 Coatings, MLI, 1.5 W Heater)"] <-->|"T (IF-009..011)"| EPS
    THM <-->|"T (Detector Stability)"| PAY

    ADCS <-->|"SPI / I2C (IF-012)"| OBC
    PAY -->|"Time-Tagged Frames (IF-013)"| OBC
    OBC <-->|"CCSDS / AX.25 (IF-014)"| COM
    COM <-->|"UHF 9.6 kbps / S-Band 1 Mbps (IF-015)"| GND["Ground Segment<br/>(3.0 m S-Band + UHF Yagi)"]
    PAY -.->|"30° Unobstructed Nadir FOV (IF-004)"| NADIR(("Earth Nadir Target"))
```

---

## 3D Mechanical Packaging (FreeCAD 1.1.1)

Generated directly from [build_atmos3u_cad.py](cad/build_atmos3u_cad.py) and [export_exploded_and_meshes.py](cad/export_exploded_and_meshes.py), verifying CDS Rev. 14.1 outer rail bounds, `4.5 mm` stowed wing protrusion, `7.0 mm` internal wall clearance, and `0.0 mm³` boolean intrusion into the `30°` nadir optical FOV cone.

| Assembled Isometric View | Exploded Stack & Subsystem View |
| :---: | :---: |
| ![ATMOS-3U Assembled FreeCAD View](assets/cad_assembled_view.png) | ![ATMOS-3U Exploded FreeCAD View](assets/cad_exploded_view.png) |

---

## Interactive Engineering Dashboard (Plotly + Streamlit)

Launch locally with `streamlit run dashboard/app.py` to filter requirements, inspect Phase 2 trade-study rankings, review FreeCAD Z-axis bay packaging and budgets, and audit FMEA/risk/V&V closure.

| Requirements & Trade-Off Studies | Packaging, Budgets & Risk Mitigation |
| :---: | :---: |
| ![Dashboard Requirements and Trade Studies](assets/dashboard_overview.png) | ![Dashboard Budgets and Risk Mitigation](assets/dashboard_budgets_risks.png) |

---

## Lifecycle Phases Completed

| Phase | Scope | Status |
| :--- | :--- | :---: |
| **Phase 1** | Mission Definition, Authoritative Standards Register, 38 Verifiable Requirements, Python Requirements Validation & RTM CLI, and Pytest Suite | **Complete** |
| **Phase 2** | Functional Decomposition, N2 / Interface Control Register, Conceptual Component Baseline, Quantitative Trade-Off Studies, and Cross-Artifact Validation | **Complete** |
| **Phase 3** | FreeCAD 3U Mechanical Packaging (`.FCStd`/`.step`), Mass/CG/MOI, Power/DoD, Transient Thermal, RF/Data Budgets, and Structural Sizing | **Complete** |
| **Phase 4** | FMEA & Risk Register, 4-Stage Ground AIV Plan & 38-Row VCD, Interactive Plotly/Streamlit Dashboard, and GitHub Actions CI | **Complete** |

---

## Quick Start & Reproduction

### 1. Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Full Validation & Automated Test Suite

```bash
python -m src.requirements_manager --validate --summary
python -m src.architecture_validator
python -m src.trade_studies
python -m src.budgets
python -m src.structural_analysis
python -m src.risk_and_verification
pytest -v
```

### 3. Regenerate FreeCAD CAD & Launch Dashboard

```bash
# Regenerate FreeCAD (.FCStd / .step) models and geometric verification JSON (macOS FreeCAD 1.1.1)
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_atmos3u_cad.py
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/export_exploded_and_meshes.py

# Launch interactive Plotly + Streamlit dashboard
streamlit run dashboard/app.py
```

---

## Repository Index

- **Configuration & Requirements:** [mission_config.json](config/mission_config.json) | [system_requirements.csv](data/requirements/system_requirements.csv) | [01_mission_definition.md](docs/01_mission_definition.md) | [02_system_requirements.md](docs/02_system_requirements.md)
- **Standards & Decisions:** [references.md](docs/references.md) | [engineering_decision_log.md](docs/engineering_decision_log.md)
- **Architecture & Interfaces:** [01_functional_architecture.md](architecture/01_functional_architecture.md) | [02_subsystem_architecture.md](architecture/02_subsystem_architecture.md) | [03_interface_control_document.md](architecture/03_interface_control_document.md) | [conceptual_components.csv](data/components/conceptual_components.csv)
- **Trade Studies & Budgets:** [trade_studies_summary.md](analysis/trade_studies_summary.md) | [01_engineering_budgets.md](analysis/01_engineering_budgets.md) | [02_structural_sizing.md](analysis/02_structural_sizing.md)
- **FreeCAD CAD:** [build_atmos3u_cad.py](cad/build_atmos3u_cad.py) | [atmos3u_3u_assembly.FCStd](cad/atmos3u_3u_assembly.FCStd) | [atmos3u_exploded_assembly.FCStd](cad/atmos3u_exploded_assembly.FCStd) | [cad_geometry_verification.json](cad/cad_geometry_verification.json)
- **Risk, AIV & V&V:** [fmea_register.csv](data/risks/fmea_register.csv) | [risk_register.csv](data/risks/risk_register.csv) | [verification_control_matrix.md](reports/verification_control_matrix.md) | [aiv_and_verification_plan.md](reports/aiv_and_verification_plan.md)
- **Dashboard & Phase Reports:** [app.py](dashboard/app.py) | [phase1_completion_report.md](reports/phase1_completion_report.md) | [phase2_completion_report.md](reports/phase2_completion_report.md) | [phase3_completion_report.md](reports/phase3_completion_report.md) | [phase4_completion_report.md](reports/phase4_completion_report.md)
