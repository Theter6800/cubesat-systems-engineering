# Engineering Decision Log

This log records key Phase 1 systems engineering, architectural, and software design decisions, along with their rationale, alternatives considered, and traceability impact.

---

## EDL-001: Selection of a Non-Propulsive Nadir Thermal & Space Environment Payload

- **Date / Phase:** Phase 1
- **Status:** Accepted
- **Decision:** Define **ATMOS-3U** around a non-propulsive **Nadir Multi-Spectral Thermal Radiometer & Space Environment Sensor Suite (NMTR-SES)** (~1.0 U conceptual allocation) in a conceptual `500 km` Sun-Synchronous LEO.
- **Alternatives Considered:**
  1. Pure bus-only beacon CubeSat (insufficient payload interface complexity for systems engineering portfolio).
  2. Propulsion-equipped orbit-raising demonstrator (violates non-propulsive constraint and shifts focus away from mechanical packaging and SE integration).
  3. High-resolution telescope requiring sub-arcminute pointing (disproportionate ADCS/optical complexity for a 3U conceptual educational baseline).
- **Rationale:** A nadir thermal radiometer + space environment sensor suite drives meaningful cross-subsystem coupling — optical aperture/FOV cut-outs in the 3U structure, ADCS nadir pointing, thermal stability of detectors, S-band payload data downlink, and synchronized OBC telemetry — while remaining realistic inside a non-propulsive 3U bus.

---

## EDL-002: Conservative 4.00 kg Mass Target Within the 6.00 kg CDS Rev. 14.1 Limit

- **Date / Phase:** Phase 1
- **Status:** Accepted
- **Decision:** Adopt `≤ 4.00 kg` as the conceptual spacecraft target mass (`SYS-002`) while recording `6.00 kg` as the hard upper limit of Cal Poly **CDS Rev. 14.1** (`SYS-001` / `STR-001`).
- **Alternatives Considered:**
  1. Designing directly up to `6.00 kg`.
- **Rationale:** While CDS Rev. 14.1 increased the nominal 3U maximum mass to `6.00 kg`, many educational/rideshare deployers and legacy P-POD configurations retain `4.00 kg` allocations or impose tighter CG/mass brackets. Targeting `4.00 kg` preserves a `2.00 kg` margin against CDS Rev. 14.1 and keeps structural rail loads conservative.

---

## EDL-003: Separation of Reference Standards vs. Assumed Conceptual Targets

- **Date / Phase:** Phase 1
- **Status:** Accepted
- **Decision:** Maintain an explicit `assumptions` column in `data/requirements/system_requirements.csv` and a classification field in `config/mission_config.json` separating standard reference values (e.g., CDS Rev. 14.1 envelope) from conceptual design targets (e.g., `500 km` orbit, `±2.0°` pointing, `≥ 6 dB` RF margin).
- **Rationale:** In spacecraft systems engineering, conflating arbitrary design allocations with fixed external constraints obscures which numbers can be traded in Phase 2. Explicit tagging prevents false compliance claims and supports sensitivity analysis during trade studies.

---

## EDL-004: Dual-Band UHF (TT&C) + S-Band (Payload Downlink) Baseline Architecture

- **Date / Phase:** Phase 1
- **Status:** Accepted (Subject to Phase 2 Trade Study Verification)
- **Decision:** Specify a UHF transceiver for low-rate robust TT&C/beacon (`COM-001`) paired with an S-band downlink capability for payload science data (`COM-002`).
- **Alternatives Considered:**
  1. UHF-only communications for both TT&C and payload.
  2. X-band high-rate downlink.
- **Rationale:** UHF provides omnidirectional/near-omnidirectional recovery during LEOP detumbling and safe mode, whereas S-band prevents science data bottlenecks during short LEO passes without the power/pointing penalties of X-band. Phase 2 link and power trade studies will verify exact data volume closure.

---

## EDL-005: Standard-Library Python Core for Phase 1 Requirements Management

- **Date / Phase:** Phase 1
- **Status:** Accepted
- **Decision:** Implement `src/requirements_manager.py` using Python 3.9+ standard-library modules (`csv`, `dataclasses`, `argparse`, `pathlib`, `collections`, `typing`) with `pytest` as the only Phase 1 external dependency.
- **Alternatives Considered:**
  1. Requiring Pandas/Plotly/Streamlit immediately in Phase 1.
- **Rationale:** Keeping Phase 1 lightweight obeys the rule to install only phase-required dependencies, eliminates unnecessary software complexity, makes the requirements validator fast and portable in CI/CD, and keeps the data schema (`system_requirements.csv`) directly consumable by Pandas/Plotly in Phases 2–4.

---

## EDL-006: Two-Tier Verification Governance (Requirements Before CAD)

- **Date / Phase:** Phase 1
- **Status:** Accepted
- **Decision:** Require all 35+ system and subsystem requirements to pass automated structural validation (unique IDs, valid parent links, acyclic dependency graph, non-empty verification methods and acceptance criteria) before starting Phase 2 functional decomposition or Phase 3 FreeCAD modeling.
- **Rationale:** Ensures every geometry feature, mass allocation, and interface in Phase 2–3 maps cleanly to an approved requirement ID (`MIS`/`SYS` → subsystem → `VER`) and supports a formal Verification Control Document / RTM workflow aligned with ECSS-E-ST-10-02C Rev.1.

---

## EDL-007: Selection of Body-Mounted + Dual 3U Hinged Deployable Solar Wings (`TRD-EPS-01`)

- **Date / Phase:** Phase 2
- **Status:** Accepted
- **Decision:** Select `EPS-OPT-B` (Body-mounted cells + dual 3U hinged deployable wings, weighted score `8.100/10`) over body-mounted-only (`6.775/10`) and 4-wing gimballed arrays (`6.275/10`).
- **Rationale:** Analytical orbital power balance screening at `0.38` worst-case eclipse fraction shows body-mounted-only arrays yield only `3.41 W` Orbit Average Power against an assumed `5.50 W` nominal load (`-38.1%` margin, failing `EPS-001` `≥ 15%`). Dual hinged wings raise OAP to `11.19 W` (`+103.5%` conceptual margin) while keeping stowed hardware inside the `6.5 mm` CDS Rev. 14.1 protrusion zone and clear of the `30°` nadir payload FOV.

---

## EDL-008: Integrated 3-Axis Reaction Wheel + Magnetorquer ADCS Without Star Tracker (`TRD-ADCS-01`)

- **Date / Phase:** Phase 2
- **Status:** Accepted
- **Decision:** Select `ADCS-OPT-B` (3-axis reaction wheels + 3-axis magnetorquers + sun/magnetometer/IMU/nadir sensor suite, weighted score `8.150/10`) over magnetorquer-only (`6.950/10`) and star-tracker-augmented (`7.225/10`) architectures.
- **Rationale:** Magnetorquer-only control cannot reliably satisfy `ADCS-002` (`±2.0°` 3-sigma nadir pointing), whereas a miniature star tracker imposes baffle volume and stray-light constraints disproportionate to `±2.0°` / `±0.5°` sunlit targets.

---

## EDL-009: S-Band Ground Station Gain / Coding Requirement Identified via Link Screening (`TRD-COM-01`)

- **Date / Phase:** Phase 2
- **Status:** Accepted
- **Decision:** Confirm `COM-OPT-B` (UHF `9.6 kbps` TT&C + S-Band `1.0 Mbps` payload downlink, weighted score `8.500/10`) and require a `3.0 m`-class S-band ground dish (`~34.0 dBi` conceptual gain) or equivalent forward error correction coding gain.
- **Rationale:** Initial Phase 2 Friis link screening at `10°` elevation (`1694.6 km` slant range, `164.07 dB` FSPL) showed that a smaller `28.0 dBi` receiver yields only `+2.01 dB` uncoded margin at `1.0 Mbps` (failing `COM-002` `≥ 6.0 dB`), whereas a `34.0 dBi` `3.0 m`-class dish yields `+8.01 dB` margin and `150.00 MB/day` capacity at `20 min/day` contact.

---

## EDL-010: Modular Aluminum 7075 Frame with Passive Thermal + Battery Survival Heater (`TRD-STR-01`)

- **Date / Phase:** Phase 2
- **Status:** Accepted
- **Decision:** Select `STR-OPT-A` (modular Aluminum 7075-T6 frame + MLI/coatings/straps + localized battery survival heater, weighted score `8.700/10`).
- **Rationale:** Modular open-frame access directly supports `INT-002` external GSE umbilical access and PC104 stack integration, while a localized battery heater protects the `0.0 °C` Li-ion charging floor (`THM-002`) during `38%` worst-case eclipses without active heat-pipe complexity.

---

## EDL-011: Symmetric Nadir-to-Zenith 6-Bay Mechanical Packaging in FreeCAD (`SYS-001`, `STR-002`, `PAY-003`)

- **Date / Phase:** Phase 3
- **Status:** Accepted
- **Decision:** Package ATMOS-3U into six internal `86 × 86 mm` stack bays (`Bay1` NMTR-SES payload at nadir `Z = 11–107 mm` through `Bay6` GSE/harness at zenith `Z = 313–327 mm`) inside four `8.5 × 8.5 × 340.5 mm` corner rails, with dual stowed solar wings protruding `4.5 mm` on `±X`.
- **Rationale:** Placing the `0.73 kg` payload at the nadir end balanced by the `0.49 kg` EPS/battery, `0.30 kg` COM, and `0.18 kg` harness bays toward zenith places the spacecraft CG at `Z = 170.32 mm` (`ΔZ = +0.07 mm` from geometric center, well inside `±70.0 mm` `STR-002`). FreeCAD boolean geometry verification confirms `7.0 mm` internal clearance to the deployer wall (`INT-001`), `4.5 mm ≤ 6.5 mm` stowed wing protrusion, and `0.0 mm³` intrusion into the `30°` nadir optical FOV cone (`PAY-003`).

---

## EDL-012: Mixed White/Anodized Passive Surface Finish (`ε_eff = 0.70`) + Thermostatic Battery Heater (`THM-001`, `THM-002`)

- **Date / Phase:** Phase 3
- **Status:** Accepted
- **Decision:** Baseline a conceptual mixed white-coating/anodized-Al exterior (`ε_eff = 0.70`, `α_net = 0.40 BOL / 0.43 EOL`) paired with MLI isolation and a thermostatic `1.50 W` battery heater (`5.0 °C` setpoint).
- **Rationale:** Periodic transient orbital thermal simulation over `94.6-min` orbits revealed that a high-emissivity white-only surface (`ε = 0.78, α = 0.32`) over-cools the Safe Mode bus (`-25.7 °C`, violating `THM-001`) and overwhelms the heater (`-7.2 °C`), whereas an excessively absorptive finish (`α = 0.54, ε = 0.58`) overheats Hot Case (`+69.9 °C`). Balancing `ε_eff = 0.70` and `α_net = 0.40–0.43` closes all nodes (`Bus: -14.6 to +42.1 °C`; `Battery: +3.4 to +37.7 °C`; `Payload drift: 0.44 °C/min`).

---

## EDL-013: Conservative Pinned-Pinned 4-Rail Structural Sizing (`STR-003`, `STR-004`)

- **Date / Phase:** Phase 3
- **Status:** Accepted
- **Decision:** Use the four `8.5 × 8.5 mm` Al 7075-T6 corner rails (`Ixx = 6.07e-7 m^4`) as primary bending/axial load paths under conservative pinned-pinned boundary assumptions (`f1 = 853.7 Hz`) and `K_t = 2.0` fastener concentration factors.
- **Rationale:** Even under conservative analytical assumptions excluding side-panel shear stiffening, stowed fundamental frequency (`853.7 Hz >> 90.0 Hz`) and Miles' 3-sigma margins (`MoS_yield = 10.36`, `MoS_ultimate = 10.53`) demonstrate substantial preliminary margin prior to detailed Phase 4+ FEA.

---

## EDL-014: Explicit Separation of Conceptual Checks vs. Planned Ground AIV Tests (`VER-001`, `VER-003`)

- **Date / Phase:** Phase 4
- **Status:** Accepted
- **Decision:** Label all 38 Verification Control Matrix (`VCD`) rows with distinct conceptual statuses (`Conceptual Analysis Complete`, `Conceptual CAD/Design Inspection Complete`, `Automated Script Check Complete`, vs. `Planned Ground AIV Activity`) rather than marking hardware `Test` or `Demonstration` requirements as closed.
- **Rationale:** Preserves engineering integrity for a conceptual aerospace portfolio: analytical models (`budgets.py`, `structural_analysis.py`), FreeCAD geometry checks (`cad_geometry_verification.json`), and SE script gates are genuinely verified in software/CAD, while physical bench, vibration, and thermal-vacuum tests (`GSFC-STD-7000B`, `ECSS-E-ST-10-02C Rev.1`) remain explicitly planned across four ground AIV stages.

---

## EDL-015: Decoupled Plotly/Streamlit Dashboard Architecture (`dashboard/app.py`)

- **Date / Phase:** Phase 4
- **Status:** Accepted
- **Decision:** Separate portfolio data loaders and Plotly figure builders from the Streamlit `render_dashboard()` entrypoint in `dashboard/app.py`.
- **Rationale:** Allows automated `pytest` verification of every dataset loader and Plotly figure without requiring a headless browser session, while providing a clean one-command interactive Streamlit dashboard (`streamlit run dashboard/app.py`) for GitHub visitors and technical interviews.
