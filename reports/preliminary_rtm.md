# Preliminary Requirements Traceability Matrix (RTM) — ATMOS-3U

This preliminary RTM is generated directly from [system_requirements.csv](../data/requirements/system_requirements.csv) using [requirements_manager.py](../src/requirements_manager.py).

> **Note:** Verification status is `Baseline (Planned)` for Phase 1. No fabricated test results or flight compliance claims are recorded.

## Coverage Summary

- **Total Requirements:** 38
- **Root Mission Requirements:** 4
- **Derived Requirements:** 34
- **Acceptance Criteria Coverage:** 100.0%
- **Valid Verification Method Coverage:** 100.0%

### Distribution by Verification Method

| Verification Method | Count |
| :--- | ---: |
| Analysis | 16 |
| Demonstration | 4 |
| Inspection | 12 |
| Test | 6 |

## Traceability Matrix

| Req ID | Parent ID | Child IDs | Trace Path | Category | Owner | Source | Verification | Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MIS-001 | NONE | EPS-001; SYS-003; THM-001 | MIS-001 | Mission | Mission | Mission Objective OBJ-1 | Analysis | Orbit lifetime, power balance, and component duty-cycle analyses show positive mission margin across 1.0 year in 500 km SSO. | Baseline |
| MIS-002 | NONE | ADCS-002; COM-002; OBC-002; OBC-003; PAY-001; THM-003 | MIS-002 | Mission | Mission | Mission Objective OBJ-2 | Demonstration | End-to-end flat-sat/ground-loop demonstration verifies acquisition, packetization, storage, and simulated downlink of radiometer and bus sensor frames. | Baseline |
| MIS-003 | NONE | INT-003; SYS-001; SYS-002; SYS-004 | MIS-003 | Mission | Mission | Mission Objective OBJ-3 | Inspection | CAD envelope check and subsystem allocation audit confirm 3U containment and absence of any propulsion hardware. | Baseline |
| MIS-004 | NONE | VER-001; VER-002 | MIS-004 | Mission | Mission | Mission Objective OBJ-4 | Inspection | Automated requirements validation passes with zero duplicate IDs, zero orphan parent links, zero cycles, and 100% verification method coverage. | Baseline |
| SYS-001 | MIS-003 | EPS-004; INT-001; STR-001 | MIS-003 -> SYS-001 | System | System | Cal Poly CDS Rev. 14.1 | Inspection | Mechanical drawings and fit-check inspection confirm outer envelope within 100.0 x 100.0 x 340.5 +/- 0.3 mm and protrusions <= 6.5 mm. | Baseline |
| SYS-002 | MIS-003 | PAY-002; STR-002; STR-003 | MIS-003 -> SYS-002 | System | System | Cal Poly CDS Rev. 14.1 / Conceptual Target | Test | Calibrated mass measurement (or mass rollup budget in conceptual phase) confirms total mass <= 4.00 kg (hard ceiling 6.00 kg). | Baseline |
| SYS-003 | MIS-001 | ADCS-001; COM-001; OBC-001 | MIS-001 -> SYS-003 | System | System | Conceptual ConOps / NASA CubeSat 101 | Demonstration | Mode state-machine logic demonstration verifies deterministic transitions across all six modes under nominal and fault-injection triggers. | Baseline |
| SYS-004 | MIS-003 | NONE | MIS-003 -> SYS-004 | System | System | Mission Constraint / Project Scope | Inspection | System configuration list and bill of materials inspection verify zero propulsion or pyrotechnic elements. | Baseline |
| STR-001 | SYS-001 | NONE | MIS-003 -> SYS-001 -> STR-001 | Mechanical and Structural | Structure | Cal Poly CDS Rev. 14.1 | Inspection | CAD dimensional inspection and surface finish/material specification check verify CDS Rev. 14.1 rail geometry and Aluminum 7075/6061 hard-anodize treatment. | Baseline |
| STR-002 | SYS-002 | NONE | MIS-003 -> SYS-002 -> STR-002 | Mechanical and Structural | Structure | Conceptual Engineering Target / CDS Rev. 14.1 Practice | Analysis | CAD mass-property rollup and physical CG spin/balance check verify CG offset within +/- 20.0 mm (X,Y) and +/- 70.0 mm (Z). | Baseline |
| STR-003 | SYS-002 | STR-004 | MIS-003 -> SYS-002 -> STR-003 | Mechanical and Structural | Structure | Conceptual Engineering Target | Analysis | Finite-element modal analysis (and future sine-sweep test) confirms first stowed structural mode >= 90.0 Hz. | Baseline |
| STR-004 | STR-003 | NONE | MIS-003 -> SYS-002 -> STR-003 -> STR-004 | Mechanical and Structural | Structure | Conceptual Engineering Target / GSFC-STD-7000B Reference | Analysis | Structural stress analysis under conceptual GSFC-STD-7000B GEVS reference loads shows minimum yield MoS >= 0.25 and ultimate MoS >= 0.35. | Baseline |
| EPS-001 | MIS-001 | ADCS-003; EPS-002; EPS-003 | MIS-001 -> EPS-001 | Electrical Power | EPS | Conceptual Engineering Target | Analysis | Orbital power budget model demonstrates Orbit Average Power generation >= 1.15 x Orbit Average Load at 0.38 worst-case eclipse fraction. | Baseline |
| EPS-002 | EPS-001 | THM-002 | MIS-001 -> EPS-001 -> EPS-002 | Electrical Power | EPS | Conceptual Engineering Target | Analysis | Energy storage sizing analysis confirms nominal DoD <= 30% and peak/contingency DoD <= 50% at end-of-life derated capacity. | Baseline |
| EPS-003 | EPS-001 | INT-002 | MIS-001 -> EPS-001 -> EPS-003 | Electrical Power | EPS | Conceptual Engineering Target | Test | Bench electrical load and fault-injection test confirms rail voltage within +/- 5% across full load range and current-trip isolation within design limits. | Baseline |
| EPS-004 | SYS-001 | COM-003 | MIS-003 -> SYS-001 -> EPS-004 | Electrical Power | EPS | Cal Poly CDS Rev. 14.1 | Inspection | Electrical schematic inspection and continuity test confirm >= 3 independent inhibits keep all active loads and RF transmitters unpowered when stowed. | Baseline |
| THM-001 | MIS-001 | NONE | MIS-001 -> THM-001 | Thermal | Thermal | Conceptual Engineering Target | Analysis | Multi-node orbital thermal balance analysis predicts min >= -20.0 degC (cold case) and max <= +60.0 degC (hot case) with >= 5 degC design margin. | Baseline |
| THM-002 | EPS-002 | NONE | MIS-001 -> EPS-001 -> EPS-002 -> THM-002 | Thermal | Thermal | Conceptual Engineering Target | Analysis | Thermal model (with conceptual survival heater sizing if needed) demonstrates battery temperatures within 0 to +45 degC (charge) and -10 to +50 degC (discharge). | Baseline |
| THM-003 | MIS-002 | NONE | MIS-002 -> THM-003 | Thermal | Thermal | Conceptual Engineering Target | Analysis | Transient thermal simulation over a 10-minute payload acquisition window shows detector housing rate <= 1.0 degC/min and excursion within +/- 5.0 degC. | Baseline |
| COM-001 | SYS-003 | NONE | MIS-001 -> SYS-003 -> COM-001 | Communication | Communication | Conceptual Engineering Target | Analysis | RF link budget analysis at worst-case slant range (10 deg elevation) demonstrates >= 6.0 dB Eb/N0 margin for both uplink and downlink. | Baseline |
| COM-002 | MIS-002 | NONE | MIS-002 -> COM-002 | Communication | Communication | Conceptual Engineering Target | Analysis | Contact-time and S-band link budget calculations confirm daily generated payload/bus data <= 80% of daily downlink capacity with >= 6.0 dB margin. | Baseline |
| COM-003 | EPS-004 | NONE | MIS-003 -> SYS-001 -> EPS-004 -> COM-003 | Communication | Communication | Cal Poly CDS Rev. 14.1 | Test | Hardware-in-the-loop timing test verifies zero RF output for >= 2700 s and zero deployable actuation for >= 1800 s after deployment switch release. | Baseline |
| OBC-001 | SYS-003 | NONE | MIS-001 -> SYS-003 -> OBC-001 | Onboard Computing | OBC | Conceptual Engineering Target | Test | Software fault-injection test demonstrates watchdog reset and Safe Mode recovery within <= 60 s following simulated processor hang. | Baseline |
| OBC-002 | MIS-002 | NONE | MIS-002 -> OBC-002 | Onboard Computing | OBC | Conceptual Engineering Target | Analysis | Data volume sizing calculation confirms 7 days of nominal payload + bus telemetry consumes <= 70% of 4.0 GB non-volatile memory. | Baseline |
| OBC-003 | MIS-002 | NONE | MIS-002 -> OBC-003 | Onboard Computing | OBC | Conceptual Engineering Target | Demonstration | End-to-end data handling demonstration verifies packet timestamp jitter/drift <= 100 ms relative to reference OBC clock over a 24-hour bench run. | Baseline |
| ADCS-001 | SYS-003 | NONE | MIS-001 -> SYS-003 -> ADCS-001 | Attitude Control | ADCS | Conceptual Engineering Target | Analysis | 3-axis rotational dynamics simulation with B-dot magnetorquer control demonstrates rate convergence from 15.0 deg/s to <= 0.5 deg/s within <= 24 hours. | Baseline |
| ADCS-002 | MIS-002 | ADCS-004 | MIS-002 -> ADCS-002 | Attitude Control | ADCS | Conceptual Engineering Target | Analysis | Closed-loop 3-axis ADCS pointing simulation including reaction wheel and disturbance torque budgets achieves <= 2.0 deg (3-sigma) and <= 0.1 deg/s stability. | Baseline |
| ADCS-003 | EPS-001 | NONE | MIS-001 -> EPS-001 -> ADCS-003 | Attitude Control | ADCS | Conceptual Engineering Target | Analysis | Power-attitude coupled simulation confirms positive net orbital power in Sun-Safe orientation using coarse sun sensors and magnetorquers. | Baseline |
| ADCS-004 | ADCS-002 | NONE | MIS-002 -> ADCS-002 -> ADCS-004 | Attitude Control | ADCS | Conceptual Engineering Target | Analysis | Attitude estimation covariance/EKF simulation using magnetometer, sun sensor, and IMU models achieves <= 0.5 deg (3-sigma) knowledge in sunlight. | Baseline |
| PAY-001 | MIS-002 | PAY-003 | MIS-002 -> PAY-001 | Payload | Payload | Mission Objective OBJ-2 | Test | Bench radiometric calibration and environmental sensor functional test verify expected digital counts, calibration curve linearity, and telemetry packet structure. | Baseline |
| PAY-002 | SYS-002 | NONE | MIS-003 -> SYS-002 -> PAY-002 | Payload | Payload | Conceptual Engineering Target | Inspection | Mechanical layout audit, mass budget, and power budget confirm payload <= 1.0 U, <= 0.80 kg, and <= 3.0 W orbit-average. | Baseline |
| PAY-003 | PAY-001 | NONE | MIS-002 -> PAY-001 -> PAY-003 | Payload | Payload | Conceptual Engineering Target | Inspection | CAD 3D line-of-sight cone clearance inspection confirms zero structural or deployed-antenna intrusion inside the 30.0 deg nadir FOV cone. | Baseline |
| INT-001 | SYS-001 | NONE | MIS-003 -> SYS-001 -> INT-001 | Integration | Integration | Conceptual Engineering Target | Inspection | CAD clearance analysis and mechanical assembly checklist confirm >= 2.0 mm clearance and locking fastener specifications on all structural joints. | Baseline |
| INT-002 | EPS-003 | NONE | MIS-001 -> EPS-001 -> EPS-003 -> INT-002 | Integration | Integration | NASA CubeSat 101 / Conceptual Practice | Demonstration | Assembly and integration procedure demonstration verifies battery charging and OBC telemetry readout via the external access port with panels closed. | Baseline |
| INT-003 | MIS-003 | NONE | MIS-003 -> INT-003 | Integration | Integration | ECSS-E-ST-10C Rev.1 / NASA SP-2016-6105 Rev 2 | Inspection | Document review confirms 100% of subsystem-to-subsystem interfaces mapped in the ICD and N2 matrix with zero unresolved conflicts. | Baseline |
| VER-001 | MIS-004 | VER-003 | MIS-004 -> VER-001 | Verification | Verification | ECSS-E-ST-10-02C Rev.1 / ECSS-E-ST-10-06C | Inspection | Automated requirements validation confirms 100% of requirements have a valid verification method and non-empty acceptance criteria. | Baseline |
| VER-002 | MIS-004 | NONE | MIS-004 -> VER-002 | Verification | Verification | NASA SP-2016-6105 Rev 2 / ECSS-E-ST-10C Rev.1 | Test | Automated Pytest suite executes against system_requirements.csv and passes all structural, dependency, and schema integrity checks. | Baseline |
| VER-003 | VER-001 | NONE | MIS-004 -> VER-001 -> VER-003 | Verification | Verification | GSFC-STD-7000B / ECSS-E-ST-10-02C Rev.1 | Inspection | Verification matrix and Phase 4 AIV plan map all Test/Demonstration/Analysis/Inspection requirements to defined test articles and pass/fail criteria. | Baseline |
