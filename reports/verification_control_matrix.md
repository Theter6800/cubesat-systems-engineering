# Verification Control Matrix (VCD) — ATMOS-3U

Aligned conceptually with **ECSS-E-ST-10-02C Rev.1 (Annex B: VCD)**.

> **Verification Honesty Disclaimer:** This matrix clearly separates **conceptual analytical/CAD/script checks** executed in Phases 1–4 from **planned physical ground AIV tests/demonstrations**. No hardware has been built and no physical environmental or bench test results are claimed.

## Conceptual Status Summary

| Conceptual Evidence Status | Requirement Count |
| :--- | ---: |
| Automated Script Check Complete | 3 |
| Conceptual Analysis Complete | 10 |
| Conceptual Analysis Complete (Physical Spin Planned) | 1 |
| Conceptual Analysis Complete (Physical Test Planned) | 1 |
| Conceptual Analysis Complete (Random Vibe Planned) | 1 |
| Conceptual Analysis Complete (Sine Sweep Planned) | 1 |
| Conceptual Analysis Complete (TVAC Planned) | 3 |
| Conceptual CAD/Design Inspection Complete | 7 |
| Conceptual Design Inspection Complete | 1 |
| Conceptual Design Inspection Complete (Continuity Planned) | 1 |
| Conceptual Planning Complete | 1 |
| Planned Ground AIV Activity | 8 |

## Complete 38-Requirement Verification Control Table

| Req ID | Owner | Method | AIV Stage | Conceptual Status | Evidence / Planned Activity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MIS-001 | Mission | Analysis | Stage 4: Day-in-the-Life & Mission Sim | Conceptual Analysis Complete | Phase 2/3 OAP & lifetime conceptual analysis (budgets.py) |
| MIS-002 | Mission | Demonstration | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | End-to-end flat-sat radiometer + telemetry downlink demo planned |
| MIS-003 | Mission | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | FreeCAD 3U envelope + zero propulsion BOM check (cad_geometry_verification.json) |
| MIS-004 | Mission | Inspection | Stage 1: SE Governance & RTM Gate | Automated Script Check Complete | requirements_manager.py & architecture_validator.py pass 0 errors |
| SYS-001 | System | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | FreeCAD 100x100x340.5 mm + 4.5 mm protrusion check; physical fit-check planned |
| SYS-002 | System | Test | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual Analysis Complete (Physical Test Planned) | 3.73 kg mass rollup (budgets.py); calibrated scale measurement planned |
| SYS-003 | System | Demonstration | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | 6-mode FSW state-machine transition demo on flat-sat planned |
| SYS-004 | System | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | Zero propulsion/pyro components in conceptual_components.csv |
| STR-001 | Structure | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | 4 corner rails in FreeCAD; physical hard-anodize/roughness inspection planned |
| STR-002 | Structure | Analysis | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual Analysis Complete (Physical Spin Planned) | CG offset (0.0, 0.0, +0.07) mm in budgets.py; physical CG check planned |
| STR-003 | Structure | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete (Sine Sweep Planned) | f1 = 853.7 Hz Euler-Bernoulli estimate (structural_analysis.py); FEA & vibe test planned |
| STR-004 | Structure | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete (Random Vibe Planned) | Miles 3-sigma MoS_y=10.36, MoS_u=10.53 (structural_analysis.py); vibe test planned |
| EPS-001 | EPS | Analysis | Stage 4: Day-in-the-Life & Mission Sim | Conceptual Analysis Complete | +81.0% OAP margin at 0.38 eclipse (budgets.py) |
| EPS-002 | EPS | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete | 7.7% nominal / 9.7% peak DoD on 45 Wh pack (budgets.py) |
| EPS-003 | EPS | Test | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | Bench 3.3 V / 5.0 V load regulation & over-current trip test planned |
| EPS-004 | EPS | Inspection | Stage 4: Day-in-the-Life & Deployer Closeout | Conceptual Design Inspection Complete (Continuity Planned) | 3-inhibit architecture in ICD IF-002; stowed continuity test planned |
| THM-001 | Thermal | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete (TVAC Planned) | Transient orbital bus [-14.6, +42.1] degC (budgets.py); TVAC planned |
| THM-002 | Thermal | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete (TVAC Planned) | Heated battery [+3.4, +37.7] degC (budgets.py); TVAC cold soak planned |
| THM-003 | Thermal | Analysis | Stage 3: Environmental Screening Concept | Conceptual Analysis Complete (TVAC Planned) | Detector drift 0.44 degC/min <= 1.0 degC/min (budgets.py); TVAC planned |
| COM-001 | Communication | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | UHF 9.6 kbps +12.45 dB margin at 10 deg elev (budgets.py) |
| COM-002 | Communication | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | S-Band 1.0 Mbps +8.01 dB margin (3.0 m dish), 150 MB/day cap (budgets.py) |
| COM-003 | Communication | Test | Stage 4: Day-in-the-Life & Deployer Closeout | Planned Ground AIV Activity | HIL >=1800 s deployable & >=2700 s RF hold-off timer test planned |
| OBC-001 | OBC | Test | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | Hardware watchdog <=60 s fault-injection reset test planned |
| OBC-002 | OBC | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | 7-day data = 210 MB (5.13% of 4096 MB NVM) (budgets.py) |
| OBC-003 | OBC | Demonstration | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | 24-hour bench time-tag <=100 ms drift demonstration planned |
| ADCS-001 | ADCS | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | Allocated 3-axis MTQ detumble suite in TRD-ADCS-01; dynamic sim planned |
| ADCS-002 | ADCS | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | 3-axis RW/MTQ baseline selected in TRD-ADCS-01; HIL/closed-loop sim planned |
| ADCS-003 | ADCS | Analysis | Stage 4: Day-in-the-Life & Mission Sim | Conceptual Analysis Complete | Sun-Safe low-power mode sized in power_energy_budget.csv |
| ADCS-004 | ADCS | Analysis | Stage 1: Flat-Sat & Bench Functional | Conceptual Analysis Complete | Sun/Mag/IMU/Nadir sensor suite selected in TRD-ADCS-01; EKF covariance sim planned |
| PAY-001 | Payload | Test | Stage 1: Flat-Sat & Bench Functional | Planned Ground AIV Activity | Bench radiometric calibration & sensor functional test planned |
| PAY-002 | Payload | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | 0.73 kg <= 0.80 kg, 0.85 U <= 1.00 U, <= 3.0 W OAP (budgets.py) |
| PAY-003 | Payload | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | FreeCAD 30 deg FOV boolean intersection = 0.0 mm^3 |
| INT-001 | Integration | Inspection | Stage 2: Mechanical Fit-Check & Mass/CG | Conceptual CAD/Design Inspection Complete | 7.0 mm wall clearance >= 2.0 mm in FreeCAD; fastener torque inspection planned |
| INT-002 | Integration | Demonstration | Stage 4: Day-in-the-Life & Deployer Closeout | Planned Ground AIV Activity | External GSE umbilical battery charge & telemetry demo planned |
| INT-003 | Integration | Inspection | Stage 1: SE Governance & RTM Gate | Conceptual Design Inspection Complete | 18 interfaces & N2 matrix documented in 03_interface_control_document.md |
| VER-001 | Verification | Inspection | Stage 1: SE Governance & RTM Gate | Automated Script Check Complete | 100% verification method & acceptance criteria check (requirements_manager.py) |
| VER-002 | Verification | Test | Stage 1: SE Governance & RTM Gate | Automated Script Check Complete | 17/17 Pytest checks passing including duplicate/cycle/orphan tests |
| VER-003 | Verification | Inspection | Stage 4: Day-in-the-Life & Deployer Closeout | Conceptual Planning Complete | 4-stage AIV plan & 38-row VCD documented in aiv_and_verification_plan.md |
