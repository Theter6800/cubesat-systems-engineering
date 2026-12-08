# Subsystem Architecture — ATMOS-3U

**Phase:** Phase 2 — Functional Architecture & Trade-Off Studies  
**Conceptual Component Catalog:** [conceptual_components.csv](../data/components/conceptual_components.csv)  

> **Conceptual Hardware Notice:** All subsystem components listed below represent **conceptual representative hardware classes** sized for systems engineering integration and trade analysis. No specific commercial vendor flight qualification or unverified datasheet claims are made.

---

## 1. Space Segment Physical & Functional Block Architecture

```text
                +-----------------------------------------------+
                |      3U Primary Structure & Rails (Al 7075)   |
                |      100.0 x 100.0 x 340.5 +/- 0.3 mm         |
                +-----------------------+-----------------------+
                                        |
      +---------------------------------+---------------------------------+
      |                                 |                                 |
      v                                 v                                 v
+-----------+                  +-----------------+               +----------------+
|    EPS    |---3.3V / 5.0V--->|  OBC + 4GB NVM  |<--SPI/I2C---->|      ADCS      |
| Dual Wings|   (Inhibited     | Mode/FDIR/Clock |               | 3-Axis RW + MTQ|
| + 45Wh Li |    in Deployer)  +--------+--------+               | Sun/Mag/IMU/Nad|
+-----+-----+                           |                        +-------+--------+
      |                                 | Data / Cmd                     | Pointing
      | 3.3V / 5.0V                     v                                | (+/-2 deg)
      |                        +-----------------+                       v
      +----------------------->|   COM (UHF +    |               +----------------+
      |                        |     S-Band)     |               |    PAYLOAD     |
      |                        +--------+--------+               |   NMTR-SES     |
      |                                 |                        | (<=1U, <=0.8kg)|
      +---------------------------------+----------------------->+----------------+
                                        |                                |
                                  RF Downlink                      Nadir >=30 deg
                                 (Ground Pass)                      Unobstructed FOV
```

---

## 2. Subsystem Allocation Summary (Baseline Selected Architecture)

Calculated directly from [conceptual_components.csv](../data/components/conceptual_components.csv):

| Subsystem | Conceptual Representative Hardware Class | Mass (kg) | Volume (U) | Nominal Power (W) | Peak Power (W) | Key Governing Requirements |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Structure** | 3U Al 7075-T6 skeleton frame, rails, fasteners, switch mounts | 0.92 | 0.40 | 0.00 | 0.00 | `SYS-001`, `STR-001`–`STR-004` |
| **EPS** | PC104 EPS board, ~45 Wh Li-ion pack, body + dual 3U deployable wings | 0.91 | 0.52 | 0.35 | 1.90 | `EPS-001`–`EPS-004` |
| **Thermal** | Passive MLI, coatings, thermal straps, RTD sensors | 0.10 | 0.05 | 0.05 | 0.10 | `THM-001`–`THM-003` |
| **OBC** | Flight processor, hardware watchdog, ≥ 4 GB NVM | 0.11 | 0.10 | 0.90 | 1.40 | `SYS-003`, `OBC-001`–`OBC-003` |
| **ADCS** | 3-axis reaction wheels, magnetorquers, sun/mag/IMU/nadir sensors | 0.48 | 0.45 | 1.60 | 3.80 | `ADCS-001`–`ADCS-004` |
| **Communication** | UHF TT&C + deployable antenna; S-band TX + patch antenna | 0.30 | 0.22 | 0.55 | 8.30 | `COM-001`–`COM-003` |
| **Payload** | NMTR-SES thermal radiometer + thermal/radiation sensor board | 0.73 | 0.85 | 2.65* | 3.40 | `PAY-001`–`PAY-003` |
| **Integration** | Harness backplane, connectors, external GSE umbilical port | 0.18 | 0.15 | 0.05 | 0.05 | `INT-001`–`INT-003` |
| **Baseline Total** | **All Subsystems** | **3.73** | **2.74** | **6.15*** | **18.95** | **`SYS-002` (≤ 4.00 kg)** |

*\*Note: Payload `2.65 W` reflects active nominal power; with a conceptual 65% science duty cycle, orbit-average spacecraft load is ~`5.43 W` (`≤ 3.0 W` payload orbit-average limit per `PAY-002`).*

---

## 3. Preliminary Margin Check Against Phase 1 Targets

- **Total Mass Rollup:** `3.73 kg` vs. `4.00 kg` conservative target (`SYS-002`) → **`0.27 kg` (`6.75%`) unallocated margin** (`2.27 kg` below the `6.00 kg` CDS Rev. 14.1 ceiling).
- **Payload Resource Check (`PAY-002`):**
  - Mass: `0.73 kg ≤ 0.80 kg` (`8.75%` margin)
  - Volume: `0.85 U ≤ 1.00 U` (`15.0%` margin)
  - Power: `2.65 W` active / `~1.72 W` duty-cycled `≤ 3.00 W` orbit-average limit
- **Total 3U Volume Check:** `2.74 U ≤ 3.00 U` (`0.26 U` packaging/clearance reserve for `INT-001`).

Detailed mass/CG/MOI, power, thermal, and RF budgets with sensitivity sweeps will be developed in **Phase 3**.
