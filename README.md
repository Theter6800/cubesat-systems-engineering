# CubeSat Systems Engineering & Subsystem Integration — ATMOS-3U

An end-to-end conceptual spacecraft systems engineering portfolio project for a representative non-propulsive **3U CubeSat** (**ATMOS-3U**: *Atmospheric & Thermal Monitoring Orbital System — 3U*), built with an emphasis on requirements traceability, mechanical packaging, subsystem integration, and verification planning.

> **Disclaimer:** This is an independent **conceptual educational engineering study**, not a flight-qualified spacecraft. No fabricated test measurements, unverified vendor specifications, or formal standard compliance claims are made. All conceptual design assumptions are explicitly labeled.

---

## Current Project Status: Phases 1–4 Complete

| Phase | Scope | Status |
| :--- | :--- | :--- |
| **Phase 1** | Mission Definition, Authoritative Standards Register, 38 Verifiable Requirements, Python Requirements Validation & RTM CLI, Pytest Suite, and Phase 1 Documentation | **Complete** |
| **Phase 2** | Functional Decomposition, N2 / Interface Control Register, Conceptual Component Baseline, Quantitative Trade-Off Studies, and Cross-Artifact Validation | **Complete** |
| **Phase 3** | FreeCAD 3U Mechanical Packaging (`.FCStd`/`.step`), Mass/CG/MOI, Power/DoD, Transient Thermal, RF/Data Budgets, and Structural Sizing | **Complete** |
| **Phase 4** | FMEA & Risk Register, 4-Stage AIV Plan & 38-Row VCD, and Interactive Plotly/Streamlit Dashboard | **Complete** |

---

## Why Requirements Engineering Precedes CAD Modeling

In aerospace systems engineering (**NASA/SP-2016-6105 Rev 2**, **ECSS-E-ST-10C Rev.1**), jumping straight into 3D CAD or hardware selection produces unverified point designs that break when subsystem couplings (deployer clearances, FOV cones, CG limits, thermal paths, and power budgets) are evaluated. Phase 1 establishes the validated baseline of **38 testable requirements** and bidirectional traceability before any Phase 2 trade studies or Phase 3 FreeCAD packaging begin.

---

## Repository Structure

```text
cubesat-systems-engineering/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── config/
│   └── mission_config.json
├── data/
│   ├── requirements/
│   │   └── system_requirements.csv
│   ├── components/
│   ├── budgets/
│   ├── interfaces/
│   └── risks/
├── docs/
│   ├── 01_mission_definition.md
│   ├── 02_system_requirements.md
│   ├── references.md
│   └── engineering_decision_log.md
├── architecture/
├── cad/
├── analysis/
├── src/
│   ├── __init__.py
│   └── requirements_manager.py
├── dashboard/
├── reports/
│   ├── preliminary_rtm.csv
│   ├── preliminary_rtm.md
│   └── phase1_completion_report.md
├── tests/
│   └── test_requirements.py
└── assets/
```

---

## Quick Start (Phase 1 Reproduction)

### 1. Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Validate Requirements & Export Preliminary RTM

```bash
python -m src.requirements_manager \
  --input data/requirements/system_requirements.csv \
  --validate \
  --summary \
  --export-rtm-csv reports/preliminary_rtm.csv \
  --export-rtm-md reports/preliminary_rtm.md
```

Filter by subsystem or verification method:

```bash
python -m src.requirements_manager --subsystem EPS
python -m src.requirements_manager --verification-method Test
```

### 3. Run Automated Verification Tests

```bash
pytest -v
```

### 4. Run Phase 2 Trade Studies & Architecture Validation

```bash
python -m src.trade_studies
python -m src.architecture_validator
```

### 5. Run Phase 3 CAD Generation, Budgets & Structural Sizing

```bash
# Regenerate FreeCAD 3U CAD (.FCStd, .step) and geometric verification JSON
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_atmos3u_cad.py

# Compute mass/CG/MOI, orbital power/DoD, transient thermal, and RF/data budgets
python -m src.budgets

# Run preliminary structural stiffness and Margin-of-Safety calculations
python -m src.structural_analysis
```

### 6. Run Phase 4 Risk/AIV Validation & Launch Interactive Dashboard

```bash
# Validate FMEA & risk register and export 38-row VCD + 4-stage AIV plan
python -m src.risk_and_verification

# Launch interactive Plotly + Streamlit portfolio dashboard
streamlit run dashboard/app.py
```

---

## Key Phase 1–4 Artifacts

- **Mission Config:** [mission_config.json](config/mission_config.json)
- **Mission Definition & Requirements:** [01_mission_definition.md](docs/01_mission_definition.md) | [02_system_requirements.md](docs/02_system_requirements.md) | [system_requirements.csv](data/requirements/system_requirements.csv)
- **Standards & Decision Log:** [references.md](docs/references.md) | [engineering_decision_log.md](docs/engineering_decision_log.md)
- **Functional & Subsystem Architecture:** [01_functional_architecture.md](architecture/01_functional_architecture.md) | [02_subsystem_architecture.md](architecture/02_subsystem_architecture.md) | [03_interface_control_document.md](architecture/03_interface_control_document.md)
- **Trade Studies:** [trade_studies.py](src/trade_studies.py) | [trade_studies_summary.md](analysis/trade_studies_summary.md) | [trade_study_scores.csv](analysis/trade_study_scores.csv)
- **FreeCAD 3U Packaging:** [build_atmos3u_cad.py](cad/build_atmos3u_cad.py) | [atmos3u_3u_assembly.FCStd](cad/atmos3u_3u_assembly.FCStd) | [atmos3u_3u_assembly.step](cad/atmos3u_3u_assembly.step) | [cad_geometry_verification.json](cad/cad_geometry_verification.json)
- **Engineering Budgets & Structural Analysis:** [budgets.py](src/budgets.py) | [01_engineering_budgets.md](analysis/01_engineering_budgets.md) | [structural_analysis.py](src/structural_analysis.py) | [02_structural_sizing.md](analysis/02_structural_sizing.md)
- **Reliability, Risk & Verification:** [fmea_register.csv](data/risks/fmea_register.csv) | [risk_register.csv](data/risks/risk_register.csv) | [risk_and_verification.py](src/risk_and_verification.py) | [verification_control_matrix.md](reports/verification_control_matrix.md) | [aiv_and_verification_plan.md](reports/aiv_and_verification_plan.md)
- **Interactive Dashboard:** [app.py](dashboard/app.py) | [README_dashboard.md](dashboard/README_dashboard.md)
- **Phase Completion Reports:** [phase1_completion_report.md](reports/phase1_completion_report.md) | [phase2_completion_report.md](reports/phase2_completion_report.md) | [phase3_completion_report.md](reports/phase3_completion_report.md) | [phase4_completion_report.md](reports/phase4_completion_report.md)
