# Functional Architecture — ATMOS-3U

**Phase:** Phase 2 — Functional Architecture & Trade-Off Studies  
**Authoritative Function Table:** [functional_decomposition.csv](functional_decomposition.csv)  

---

## 1. Functional Decomposition Tree

Following **NASA/SP-2016-6105 Rev 2** and **ECSS-E-ST-10C Rev.1**, top-level mission behavior (`F-0`) is decomposed into seven functional branches (`F-1` through `F-7`) and 20 leaf functions allocated directly to subsystems and traced back to Phase 1 requirements:

```text
F-0: Execute ATMOS-3U Non-Propulsive LEO Mission
├── F-1: Contain, Protect & Separate Spacecraft (Structure / EPS / Integration)
│   ├── F-1.1: Provide 3U Mechanical Containment & Rail Guidance [SYS-001, STR-001, INT-001]
│   ├── F-1.2: Survive Launch Structural Loads [STR-002, STR-003, STR-004]
│   ├── F-1.3: Enforce Deployment Inhibits & Hold-Off Timers [EPS-004, COM-003]
│   └── F-1.4: Provide External GSE Umbilical Access [INT-002, INT-003]
├── F-2: Generate, Store & Distribute Electrical Power (EPS)
│   ├── F-2.1: Convert Solar Irradiance to Electrical Power [EPS-001]
│   ├── F-2.2: Store Electrical Energy for Eclipse & Peak Loads [EPS-002]
│   └── F-2.3: Regulate & Protect Power Bus Rails [EPS-003, SYS-003]
├── F-3: Regulate Spacecraft & Payload Temperatures (Thermal)
│   ├── F-3.1: Manage Passive Orbital Heat Rejection & Isolation [THM-001]
│   ├── F-3.2: Maintain Battery Thermal Survival Range [THM-002]
│   └── F-3.3: Stabilize Payload Optical Detector Thermal State [THM-003]
├── F-4: Determine & Control Spacecraft Attitude (ADCS)
│   ├── F-4.1: Detumble Spacecraft Post-Deployment [ADCS-001]
│   ├── F-4.2: Estimate 3-Axis Attitude Knowledge [ADCS-004]
│   └── F-4.3: Execute 3-Axis Nadir Pointing & Sun-Safe Modes [ADCS-002, ADCS-003]
├── F-5: Manage Spacecraft Modes, Data & RF Links (OBC / Communication)
│   ├── F-5.1: Execute Mode Transitions & Watchdog FDIR [SYS-003, OBC-001]
│   ├── F-5.2: Time-Tag & Buffer Telemetry & Science Data [OBC-002, OBC-003]
│   ├── F-5.3: Operate UHF TT&C Uplink, Beacon & Backup Downlink [COM-001, COM-003]
│   └── F-5.4: Transmit High-Rate S-Band Payload Downlink [COM-002, COM-003]
├── F-6: Acquire Nadir Thermal & Environmental Telemetry (Payload)
│   ├── F-6.1: Capture Nadir Multi-Spectral Radiometer Frames [PAY-001, MIS-002]
│   ├── F-6.2: Sample Onboard Thermal & Radiation Environment [PAY-001, MIS-002]
│   └── F-6.3: Preserve Unobstructed Nadir Optical Field of View [PAY-003, INT-001]
└── F-7: Assure System Integration & Verification Readiness (Integration / Verification)
    └── Cross-cutting ICD governance, automated RTM & AIV planning [INT-003, VER-001..003]
```

---

## 2. Mode-to-Function Activation Matrix (Conceptual FFBD Mapping)

| Function ID | Launch / Stowed | LEOP / Detumble | Commissioning | Nominal | Safe | EOL Passivation |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `F-1.1` / `F-1.2` Structural & Rails | Active | Passive | Passive | Passive | Passive | Passive |
| `F-1.3` Inhibits & Hold-Off | Active (Inhibited) | Active (Timers) | Completed | Completed | Completed | Active (Permanent RF Off) |
| `F-2.1`–`F-2.3` EPS Power & Bus | Off | Active | Active | Active | Active (Load Shed) | Passivated |
| `F-3.1`–`F-3.2` Thermal & Batt Heater | Passive | Active | Active | Active | Active | Passive |
| `F-3.3` Detector Thermal Stability | Off | Off | Active | Active | Off | Off |
| `F-4.1` B-Dot Detumble | Off | Active | Standby | Standby | Standby (if rate > lim) | Off |
| `F-4.2` / `F-4.3` Attitude & Pointing | Off | Off | Active | Active (Nadir) | Active (Sun-Safe) | Off |
| `F-5.1` Mode & Watchdog FDIR | Off | Active | Active | Active | Active | Active (Final Inhibit) |
| `F-5.2` Data Storage & Timing | Off | Health Logs | Active | Active | Health Logs | Off |
| `F-5.3` UHF TT&C & Beacon | Off (≥45m) | Active (Post-45m) | Active | Active | Beacon + Cmd | Permanently Disabled |
| `F-5.4` S-Band Payload Downlink | Off | Off | Checkout | Active (Passes) | Off | Permanently Disabled |
| `F-6.1`–`F-6.3` NMTR-SES Payload | Off | Off | Calibration | Active | Off | Off |

---

## 3. Functional Flow Block Diagram (Nominal & Contingency Loop)

```text
[Deployer Ejection] -> [F-1.3 Hold-Off: >=30m Deploy / >=45m RF]
        │
        ▼
[F-2.1/2.2/2.3 Power Up] -> [F-5.1 Mode Boot] -> [F-4.1 B-Dot Detumble] + [F-5.3 UHF Beacon]
        │                                                       │
        ▼ (Rates <= 0.5 deg/s, Health Nominal)                  ▼ (Fault / Low SOC)
[F-4.2/4.3 Nadir Pointing] + [F-3.3 Detector Thermal]     [F-2.3 Load Shed] + [F-4.3 Sun-Safe]
        │
        ▼
[F-6.1/6.2 Payload Capture] -> [F-5.2 Time-Tag & Store] -> [F-5.4 S-Band Downlink]
```
