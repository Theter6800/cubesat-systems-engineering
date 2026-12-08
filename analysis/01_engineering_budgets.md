# Phase 3 Engineering Budgets — ATMOS-3U

Generated programmatically by [budgets.py](../src/budgets.py) using CAD bay coordinates from [build_atmos3u_cad.py](../cad/build_atmos3u_cad.py) and conceptual components in [conceptual_components.csv](../data/components/conceptual_components.csv).

> **Conceptual Model Notice:** All values below represent analytical conceptual sizing estimates, not verified hardware measurements or flight test results.

## 1. Mass, CG, and Moments of Inertia (`SYS-002`, `STR-002`)

- **Baseline Total Mass:** `3.73 kg` (`<= 4.00 kg` target; `0.27 kg` unallocated margin; `<= 6.00 kg` CDS Rev. 14.1 cap)
- **With 5% System Margin:** `3.917 kg` (`<= 4.00 kg` target)
- **With 10% Conceptual Contingency:** `4.103 kg` (`<= 6.00 kg` CDS limit)
- **Center of Gravity (X, Y, Z):** `(0.0, 0.0, 170.32) mm`
- **CG Offset from Geometric 3U Center (0, 0, 170.25 mm):** `ΔX = 0.0 mm`, `ΔY = 0.0 mm`, `ΔZ = 0.07 mm` (`STR-002` `±20 / ±70 mm` PASS)
- **Principal MOI (kg·m²):** `Ixx = 0.03573`, `Iyy = 0.03591`, `Izz = 0.00511`

## 2. Orbital Power & Battery Energy Budget (`EPS-001`, `EPS-002`)

- **Orbit Average Power Generation:** `11.19 W`
- **Orbit Average Load (with 10-min S-Band pass):** `6.18 W`
- **OAP Generation Margin:** `+81.0%` (`EPS-001` `>= 15%` PASS)
- **Nominal Eclipse DoD (45 Wh pack):** `7.7%` (`EPS-002` `<= 30%` PASS)
- **Peak Eclipse+Pass DoD:** `9.7%` (`EPS-002` `<= 50%` PASS)

## 3. Steady-State Thermal Balance (`THM-001`, `THM-002`, `THM-003`)

| Thermal Node | Cold Case (°C) | Hot Case (°C) | Allowable (°C) | Governing Req | Status |
| :--- | ---: | ---: | :---: | :--- | :---: |
| Bus_Avionics_Envelope | -14.6 | 42.1 | [-20, 60] | THM-001 | PASS |
| LiIon_Battery_Pack_Heated | 3.4 | 37.7 | [0, 45] | THM-002 | PASS |
| Payload_Radiometer_Detector | -13.1 | 44.6 | [-20, 55] | THM-001; THM-003 | PASS |

## 4. RF Link & Data Volume Budget (`COM-001`, `COM-002`, `OBC-002`)

- **UHF TT&C (437 MHz, 9.6 kbps, 10° elev):** `+12.45 dB` margin (`>= 6.0 dB` PASS)
- **S-Band Downlink (2250 MHz, 1.0 Mbps, 3.0 m dish):** `+8.01 dB` margin, `150.0 MB/day` capacity
- **Daily Data Volume:** `30.0 MB/day` generated (`20.0%` of S-band capacity)
- **7-Day Autonomous Buffer (`4096 MB` NVM):** `210.0 MB` (`5.13%` fill)
