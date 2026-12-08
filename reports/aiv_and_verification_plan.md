# Ground Assembly, Integration, and Verification (AIV) Plan — ATMOS-3U

**Reference Methodology:** ECSS-E-ST-10-02C Rev.1 (Verification) & GSFC-STD-7000B (GEVS conceptual taxonomy).  
**Scope:** Conceptual educational AIV roadmap fulfilling `VER-003`; no flight hardware testing performed.

## 1. Four-Stage AIV Sequence

```text
[Stage 1: Flat-Sat & Bench Functional] -> [Stage 2: Mechanical Fit & Mass/CG]
                 │                                      │
                 ▼                                      ▼
[Stage 3: Environmental Screening Concept] -> [Stage 4: Day-in-the-Life & Deployer Closeout]
```

### Stage 1 — Flat-Sat, Software & Bench Functional Verification
- **Scope:** Unstacked engineering model / flat-sat verification of OBC watchdog (`OBC-001`), 6-mode state machine (`SYS-003`), EPS 3.3 V / 5.0 V rail regulation and fault-trip (`EPS-003`), `<= 100 ms` timestamp sync (`OBC-003`), NMTR-SES bench radiometric calibration (`PAY-001`), and UHF/S-band RF loopback (`MIS-002`).
- **Mapped Requirements:** `12` functional/bench + `4` SE governance gate items.

### Stage 2 — Mechanical Assembly, Fit-Check, Mass/CG & FOV Inspection
- **Scope:** Integration of `86 × 86 mm` stack bays inside the Al 7075-T6 frame (`INT-001`), hard-anodized rail dimensional check (`STR-001`), 3U deployer fit-check (`SYS-001`), calibrated scale mass and CG verification (`SYS-002`, `STR-002`), and physical `30°` nadir FOV cone clearance check (`PAY-003`).
- **Mapped Requirements:** `9` structural/mechanical items.

### Stage 3 — Environmental Screening Concept (Vibration & Thermal-Vacuum)
- **Scope:** Conceptual environmental test planning aligned with `GSFC-STD-7000B` taxonomy: low-level sine sweep before/after random vibration (`STR-003`, `STR-004`) to confirm `>= 90 Hz` first mode and no fastener/harness loosening (`FMEA-012`), followed by thermal-vacuum (TVAC) hot/cold cycling covering `-20` to `+60 °C` bus (`THM-001`), `0 °C` heated battery survival (`THM-002`), and `<= 1.0 °C/min` radiometer stability (`THM-003`).
- **Mapped Requirements:** `6` structural/thermal/battery items.

### Stage 4 — Day-in-the-Life (DITL) & Deployer Closeout
- **Scope:** End-to-end orbital power/mode DITL simulation (`EPS-001`, `ADCS-003`), hardware-in-the-loop `30-min` deployable / `45-min` RF hold-off timer test (`COM-003`), external GSE umbilical charging and diagnostic checkout (`INT-002`), and final 3-inhibit stowed continuity verification (`EPS-004`).
- **Mapped Requirements:** `7` closeout/DITL items.
