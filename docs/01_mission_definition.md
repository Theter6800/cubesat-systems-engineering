# Mission Definition Document — ATMOS-3U

**Project:** ATMOS-3U (*Atmospheric & Thermal Monitoring Orbital System — 3U*)  
**Document Phase:** Phase 1 — Mission Definition and Requirements Engineering  
**Classification:** Conceptual Educational 3U CubeSat Technology Demonstration (Non-Flight)  
**Primary Authoring Perspective:** Systems Engineering & Mechanical Integration  

---

## 1. Why Requirements Engineering Precedes CAD and Detailed Subsystem Design

Before creating FreeCAD assemblies, selecting specific COTS components, or computing structural/thermal finite-element margins, a spacecraft project must establish **what the system must accomplish, under what constraints, and how success will be verified**. Jumping directly into CAD modeling or hardware sizing risks:

1. **Premature Point Design:** Sizing brackets, solar panels, or PCBs before bounding mass, volume, power, pointing, and thermal requirements leads to repeated structural rework when subsystem interactions emerge.
2. **Untraceable Design Choices:** Without parent-child requirement traceability from mission objectives (`OBJ-1` through `OBJ-4`) to subsystem specifications (`STR`, `EPS`, `THM`, `COM`, `OBC`, `ADCS`, `PAY`), design parameters become arbitrary rather than justified.
3. **Unverified Interfaces:** Mechanical packaging and harness routing depend directly on deployer envelopes, thermal isolation boundaries, RF keep-out zones, and payload field-of-view requirements defined during Phase 1.

Accordingly, **Phase 1 establishes the mission baseline and verifiable requirements dataset** that will govern all Phase 2+ functional decomposition, trade studies, FreeCAD mechanical packaging, budgets, and verification planning.

---

## 2. Mission Statement

> **Mission Statement:** To conceptually design, integrate, and verify a non-propulsive 3U CubeSat (**ATMOS-3U**) operating in a conceptual 500 km sun-synchronous Low Earth Orbit (LEO) to demonstrate compact multi-spectral nadir thermal/environmental sensing, autonomous onboard health telemetry logging, and dual-band UHF/S-band downlink within Cal Poly CubeSat Design Specification (CDS) Rev. 14.1 envelope constraints over a 1-year baseline operational lifetime.

---

## 3. Mission Objectives

| Objective ID | Objective Title | Description | Primary Traceable Mission Requirement(s) |
| :--- | :--- | :--- | :--- |
| **OBJ-1** | **LEO Bus Technology Demonstration** | Demonstrate reliable, power-positive, non-propulsive 3U CubeSat bus operations in LEO across launch survival, detumbling, commissioning, nominal operations, and safe-mode recovery over a conceptual 1-year baseline. | `MIS-001`, `MIS-003` |
| **OBJ-2** | **Nadir Thermal & Environmental Sensing** | Acquire calibrated, time-tagged multi-band nadir brightness-temperature frames and onboard thermal/radiation environment telemetry using a compact non-propulsive sensing payload. | `MIS-002` |
| **OBJ-3** | **Resource-Bounded Subsystem Integration** | Package and integrate all mechanical, electrical, thermal, avionics, ADCS, communications, and payload subsystems within a standard 3U CubeSat form factor without active propulsion. | `MIS-003`, `SYS-001`–`SYS-004` |
| **OBJ-4** | **Traceable Systems Engineering & Verification Readiness** | Establish complete forward and backward traceability from mission objectives through subsystem requirements to verification methods, acceptance criteria, and ground test readiness artifacts. | `MIS-004`, `VER-001`–`VER-003` |

---

## 4. Mission Success Criteria

All numerical criteria below are **assumed conceptual design targets** established for Phase 1 scoping (unless explicitly noted as a CDS Rev. 14.1 reference limit) and will be evaluated analytically in later phases.

### 4.1 Minimum Mission Success Criteria (Conceptual Baseline)
1. **Deployment & Initial Contact:** Spacecraft survives launch environment, executes post-deployment hold-off timer, detumbles to controlled angular rates, deploys antennas, and transmits an initial UHF beacon received by the ground station.
2. **Bus Health Telemetry:** Onboard computer logs and downlinks bus voltage, current, battery state-of-charge (SOC), and multi-point structural/avionics temperatures for at least 30 continuous days (assumed minimum tech-demo threshold).
3. **Payload First-Light Acquisition:** Payload acquires and downlinks at least 10 valid, time-tagged nadir thermal/environmental data packets during nominal pointing operations.

### 4.2 Full Mission Success Criteria (Conceptual Target)
1. **1-Year Operational Demonstration:** Maintain power-positive nominal and science operations for 1.0 year (assumed conceptual target) with ≥ 90% spacecraft availability outside scheduled safe-mode exercises.
2. **Science Data Return:** Acquire and downlink calibrated payload nadir scenes and synchronized onboard thermal/radiation telemetry across seasonal beta-angle variations.
3. **End-to-End Traceability & Verification:** 100% of system and subsystem requirements verified by their assigned verification method (Analysis, Inspection, Demonstration, or Test) in conceptual verification artifacts.

---

## 5. Mission Stakeholders

| Stakeholder | Role & Expectations | Key Interests / Constraints Imposed |
| :--- | :--- | :--- |
| **Principal Investigator / Payload Science Team** | Defines environmental sensing goals and data quality needs. | Payload FOV clearance, pointing stability, radiometric thermal stability, sufficient downlink volume. |
| **Systems Engineering & Integration Team** | Owns mission architecture, requirements, budgets, interfaces, and AIT planning. | Traceability, margin control, interface compatibility, verification closure before design freeze. |
| **Mechanical & Thermal Engineering Team** | Designs 3U primary/secondary structure, mechanisms, packaging, and passive thermal control. | CDS Rev. 14.1 dimensional tolerances, structural stiffness, fastener/harness access, thermal gradient limits. |
| **Avionics, EPS, ADCS & Comms Teams** | Develop/select conceptual bus subsystems and flight software modes. | Power budget closure, latch-up protection, detumble authority, RF link margin, watchdog recovery. |
| **Launch Service / Deployer Provider (External Interface)** | Provides ride-share integration via standard 3U CubeSat deployer. | Strict compliance with deployer envelope, rail roughness, mass/CG limits, deployment inhibits, and outgassing. |
| **Ground Station & Mission Operations Team** | Operates UHF/S-band ground passes, command uplink, and telemetry archiving. | Reliable beacon, predictable pass scheduling, telecommand authentication/framing, clear safe-mode telemetry. |
| **Mission Assurance & Review Board** | Evaluates risk posture, verification evidence, and phase-gate readiness. | Risk mitigation, no unverified claims, standards-aligned V&V documentation. |

---

## 6. Operational Concept (ConOps)

ATMOS-3U operates through six sequential operational modes without any onboard propulsion system:

```text
[Launch & Deployer Stowed]
        │  (Deployment switch release + hold-off timer)
        ▼
[LEOP & Detumble] ──(Fault / Low SOC)──┐
        │  (Rates damped, antenna out) ▼
        ▼                         [Safe Mode]
[Commissioning] ◄──────(Ground recovery)┘
        │  (Bus & payload checkout complete)
        ▼
[Nominal Science & Tech Demo] ──(Ground pass)──► [S-Band/UHF Downlink]
        │
        │  (End of 1-yr baseline / EOL command)
        ▼
[End-of-Life Passivation & Natural Decay]
```

1. **Launch & Stowed Mode:** Spacecraft is powered off inside a 3U deployer. Mechanical deployment switches and Remove-Before-Flight (RBF) inhibit keep all active electronics and RF transmitters unpowered.
2. **LEOP & Detumble Mode:** Upon separation, independent deployment switches close; an onboard hold-off timer prevents deployable actuation for at least 30 minutes (`1800 s`) and inhibits RF transmission for at least 45 minutes (`2700 s`) post-ejection per Cal Poly CDS Rev. 14.1 expectations. Afterward, UHF antenna deployment executes and 3-axis magnetorquers run a B-dot detumble algorithm until angular rates fall below commissioning thresholds.
3. **Commissioning Mode:** Ground station establishes two-way UHF contact, verifies EPS battery charging, thermal sensor health, ADCS 3-axis nadir pointing convergence, and performs payload dark-frame/reference calibration.
4. **Nominal Operations & Payload Mode:** During sunlit and eclipse orbital segments as scheduled, ADCS maintains nadir pointing for the optical/thermal payload while logging bus thermal and radiation-environment telemetry. During ground station passes, stored payload data is downlinked via S-band (or UHF backup).
5. **Safe Mode:** Triggered autonomously by low battery SOC, bus under-voltage, over-temperature, or OBC watchdog reset. Non-essential loads and payload are shed; ADCS enters sun-safe/low-power orientation; low-rate UHF beacon continues.
6. **End-of-Life (EOL) Mode:** At mission end, transmitters are commanded into permanent inhibit/passivation states and batteries are safely managed to prevent fragmentation. With no propulsion, orbital decay occurs passively via atmospheric drag from the assumed 500 km LEO baseline.

---

## 7. Mission Lifecycle Phases

Aligned conceptually with NASA/SP-2016-6105 Rev 2:

| Project Phase | Scope in This Portfolio Project | Execution Status |
| :--- | :--- | :--- |
| **Phase 1 — Mission Definition & Requirements Engineering** | Mission statement, objectives, ConOps, stakeholder/boundary definition, standards register, 30–40 verifiable requirements, automated validation/RTM utility, and Phase 1 documentation. | **Completed in current phase** |
| **Phase 2 — Functional Architecture & Trade-Off Studies** | Functional decomposition, N2/interface definition, subsystem architecture options, and quantitative design trade studies. | Planned (requires user approval) |
| **Phase 3 — Mechanical Packaging & Engineering Budgets** | FreeCAD 3U structural layout, mass/CG/MOI, power/energy, link, data, and thermal conceptual budgets. | Planned |
| **Phase 4 — Risk, Integration, Verification & Dashboard** | FMEA/risk register, AIT sequence, V&V matrix, and interactive Plotly/Streamlit engineering dashboard. | Planned |

---

## 8. System Boundaries

### 8.1 Included Within ATMOS-3U Space Segment Scope
- 3U primary structure, deployer interface rails, separation switches, and RBF port.
- Electrical Power System (EPS): solar arrays (body-mounted conceptual baseline; deployables evaluated in Phase 2 trade study), battery pack, power distribution, and inhibits.
- Thermal Control Subsystem (TCS): passive coatings/MLI/thermal straps, survival heaters (if required by Phase 2/3 thermal analysis), and temperature sensors.
- Attitude Determination & Control Subsystem (ADCS): sun/nadir/magnetometer/gyro sensors, magnetorquers, and reaction wheels (conceptual representative suite).
- Onboard Computer (OBC) & Flight Software: mode management, fault detection/recovery, data handling, and storage.
- Communications (COM): UHF TT&C transceiver + S-band payload downlink transmitter + antennas.
- Payload (PAY): Non-propulsive Nadir Multi-Spectral Thermal Radiometer & Space Environment Sensor Suite (NMTR-SES).

### 8.2 External Interfaces (Boundary Only — Not Designed in Space Segment)
- **Launch Vehicle / 3U Deployer:** Mechanical rail contact, deployment switch actuation, umbilical GSE access port.
- **Ground Segment:** Existing representative university/commercial UHF & S-band ground station network and mission control GUI.
- **Space Environment:** LEO solar irradiance, Earth albedo/IR, atomic oxygen, vacuum, trapped radiation, and micro-meteoroid environment.

---

## 9. Engineering Constraints

1. **No Propulsion:** Active propulsion hardware, propellant tanks, thrusters, and orbital maneuver ΔV budgets are strictly excluded.
2. **3U CubeSat Envelope (CDS Rev. 14.1 Reference):** Outer dimensions `100.0 × 100.0 mm` cross-section by `340.5 ± 0.3 mm` length, with normal surface protrusions `≤ 6.5 mm`.
3. **Mass Constraint:** Hard upper reference bound `≤ 6.00 kg` per CDS Rev. 14.1; conservative conceptual target `≤ 4.00 kg` to retain compatibility with legacy 4 kg deployer specifications and provide launch mass margin.
4. **Inhibits & RF Hold-Off:** Must incorporate physical deployment inhibits and post-separation RF/deployable hold-off per CubeSat deployer safety expectations.
5. **Conceptual Technology Constraint:** All hardware items in later phases must be treated as conceptual representative COTS classes unless backed by verified public datasheets.

---

## 10. Explicit Phase 1 Assumptions

All assumptions below are conceptual placeholders for Phase 1 requirement bounding and will be refined or parametrically analyzed in Phase 2–3:

| Assumption ID | Parameter / Topic | Conceptual Assumption Value | Rationale / Sensitivity |
| :--- | :--- | :--- | :--- |
| **ASM-01** | Reference Orbit | `500 km` circular Sun-Synchronous Orbit (`~97.4°` inclination, `~94.6 min` period) | Representative LEO Earth-observation orbit balancing atmospheric drag lifetime (< 25 yr passive decay) and radiation/link budget closure. |
| **ASM-02** | Worst-Case Eclipse Fraction | `≤ 0.38` of orbital period (~36 min eclipse) | Conservative bounding assumption for EPS energy storage and thermal cold-case sizing. |
| **ASM-03** | Target Spacecraft Mass | `≤ 4.00 kg` (conservative target within `6.00 kg` CDS Rev. 14.1 cap) | Ensures deployer compatibility and reserves margin for structural/harness growth. |
| **ASM-04** | Mission Operational Lifetime | `1.0 year` nominal LEO operation | Standard educational CubeSat technology demonstration duration. |
| **ASM-05** | Payload Resource Envelope | `≤ 1.0 U` volume, `≤ 0.80 kg` mass, `≤ 3.0 W` orbit-average power | Leaves ~2.0 U and ~3.2 kg for 3U bus avionics, EPS, ADCS, structure, and harness. |
| **ASM-06** | Pointing Targets (ADCS) | `±2.0°` nadir pointing accuracy (3-sigma conceptual target), `±0.1°/s` stability | Representative target for coarse/medium-resolution nadir thermal radiometry without high-cost star-tracker-only architectures. |
| **ASM-07** | Structural Stiffness & Vibe Targets | First natural frequency `≥ 90 Hz` (stowed); survival under conceptual random vibe up to `14.1 g_rms` (GSFC-STD-7000B GEVS reference envelope) | Standard smallsat structural stiffness target to avoid coupling with launch vehicle primary modes; exact launcher loads require manifest-specific ICD. |
| **ASM-08** | Thermal Operating Bounds | Avionics/payload `-20 °C` to `+60 °C`; Li-ion battery `0 °C` to `+45 °C` (charging), `-10 °C` to `+50 °C` (discharging) | Representative COTS CubeSat component thermal ranges; refined in Phase 3 thermal balance model. |
| **ASM-09** | Link & Data Targets | UHF TT&C (`9.6 kbps` nominal) + S-band payload downlink (`≥ 1.0 Mbps` nominal); `≥ 6 dB` conceptual link margin | Representative amateur/S-band smallsat rates for sizing data storage and ground pass closure. |

---

## 11. Out-of-Scope Activities

The following activities are **explicitly out of scope** for this project and for Phase 1:
- Any propulsion subsystem design, propellant handling, or orbital maneuvering calculations.
- Claiming formal flight qualification, NASA/ESA/ISRO launch certification, or spectrum licensing approval.
- Fabricating test data, laboratory vibration/TVAC measurements, or proprietary vendor datasheet specifications.
- Detailed PCB schematic capture, flight-code C/C++ RTOS implementation, or ground station RF hardware construction.
- Execution of Phase 2+ activities (trade studies, FreeCAD CAD models, budgets, FMEA, Streamlit dashboard) prior to Phase 1 review and user approval.
