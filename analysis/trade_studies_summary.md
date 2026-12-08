# Phase 2 Trade-Off Studies Summary — ATMOS-3U

Generated programmatically by [trade_studies.py](../src/trade_studies.py). All numerical performance estimates below use **explicit conceptual analytical assumptions** evaluated at the 500 km SSO baseline (`0.38` worst-case eclipse fraction).

## 1. Analytical Pre-Screening Models

### 1.1 Orbital Power Balance Screening (`EPS-001`)

| Solar Array Option | Effective Area (m^2) | Sunlit Raw (W) | Orbit Avg Power (W) | Assumed Load (W) | Margin (%) | Meets >=15% (`EPS-001`) |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| Body-Mounted 3U Fixed Only | 0.0280 | 6.24 | 3.41 | 5.50 | -38.1% | FAIL |
| Body + Dual 3U Hinged Deployable Wings | 0.0920 | 20.51 | 11.19 | 5.50 | +103.5% | PASS |
| 4-Wing Gimballed Deployables | 0.1500 | 33.44 | 18.24 | 5.50 | +231.7% | PASS |

### 1.2 Conceptual RF Link & Daily Capacity Screening (`COM-001`, `COM-002`)

| Band & Rate | Slant Range @ 10 deg (km) | FSPL (dB) | Conceptual Eb/N0 (dB) | Required Eb/N0 (dB) | Link Margin (dB) | Daily Cap @ 20 min (MB) | Meets >=6 dB |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| UHF TT&C (437 MHz, 9.6 kbps) | 1694.6 | 149.84 | 22.95 | 10.5 | +12.45 | 1.44 | PASS |
| S-Band Downlink (2250 MHz, 1.0 Mbps) | 1694.6 | 164.07 | 18.51 | 10.5 | +8.01 | 150.00 | PASS |

## 2. Weighted Decision Matrices

### TRD-EPS-01: EPS Solar Array Architecture

| Rank | Selected | Option ID | Candidate Architecture | Weighted Score (/10) | Rationale |
| :---: | :---: | :--- | :--- | ---: | :--- |
| 1 | YES | EPS-OPT-B | Body + Dual 3U Hinged Deployable Wings | 8.100 | Closes EPS-001 with >100% conceptual OAP cushion (~11.2 W) while clearing nadir 30 deg FOV. |
| 2 | no | EPS-OPT-A | Body-Mounted 3U Fixed Only | 6.775 | Simple and no hinges, but fails EPS-001 >=15% OAP margin (~3.4 W vs 5.5 W load). |
| 3 | no | EPS-OPT-C | 4-Wing Gimballed Deployables | 6.275 | Excessive deployment/gimbal risk and potential optical FOV interference for 3U scope. |

### TRD-ADCS-01: ADCS Sensor and Actuator Suite

| Rank | Selected | Option ID | Candidate Architecture | Weighted Score (/10) | Rationale |
| :---: | :---: | :--- | :--- | ---: | :--- |
| 1 | YES | ADCS-OPT-B | 3-Axis Reaction Wheels + Magnetorquers + Sun/Mag/IMU/Nadir | 8.150 | Meets +/-2.0 deg nadir pointing and +/-0.5 deg sunlit knowledge within 0.48 kg / 0.45 U. |
| 2 | no | ADCS-OPT-C | 3-Axis RW/MTQ + Miniature Star Tracker | 7.225 | Over-specified accuracy with star-tracker baffle volume and stray-light constraints. |
| 3 | no | ADCS-OPT-A | Magnetorquers + Sun/Mag Sensors Only | 6.950 | Cannot reliably achieve +/-2.0 deg 3-axis nadir pointing (ADCS-002). |

### TRD-COM-01: Communications and Downlink Architecture

| Rank | Selected | Option ID | Candidate Architecture | Weighted Score (/10) | Rationale |
| :---: | :---: | :--- | :--- | ---: | :--- |
| 1 | YES | COM-OPT-B | Dual-Band UHF TT&C (9.6 kbps) + S-Band Downlink (1.0 Mbps) | 8.500 | Combines omnidirectional UHF recovery with ~150 MB/day S-band downlink at >6 dB margin. |
| 2 | no | COM-OPT-C | UHF TT&C + X-Band High-Rate Downlink | 7.025 | Excessive DC power, thermal load, and narrow-beam pointing penalty for 3U baseline. |
| 3 | no | COM-OPT-A | UHF-Only (9.6 kbps TT&C + Payload) | 6.700 | Only ~1.4 MB/day capacity at 9.6 kbps over 20 min contact; bottlenecks radiometer data. |

### TRD-STR-01: Primary Structure and Thermal Control Concept

| Rank | Selected | Option ID | Candidate Architecture | Weighted Score (/10) | Rationale |
| :---: | :---: | :--- | :--- | ---: | :--- |
| 1 | YES | STR-OPT-A | Modular Al 7075 Frame + Passive Thermal + Battery Survival Heater | 8.700 | Supports modular stack assembly, GSE port access (INT-002), >=90 Hz stiffness, and 0 degC battery floor. |
| 2 | no | STR-OPT-C | CFRP Composite Frame + Active Heat Pipes/Louvers | 6.875 | Unjustified mechanical/thermal complexity and outgassing qualification burden for 3U demo. |
| 3 | no | STR-OPT-B | Monocoque Chassis + Pure Passive Thermal (No Heater) | 6.450 | Tight internal access during integration and high cold-case risk for THM-002 Li-ion charging. |
