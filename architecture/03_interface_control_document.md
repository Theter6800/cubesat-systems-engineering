# Preliminary Interface Control Document (ICD) & N2 Matrix — ATMOS-3U

**Phase:** Phase 2 — Functional Architecture & Trade-Off Studies  
**N2 Matrix Data:** [n2_interface_matrix.csv](../data/interfaces/n2_interface_matrix.csv)  
**Interface Control Register:** [interface_control_register.csv](../data/interfaces/interface_control_register.csv)  

---

## 1. Purpose

This document captures the subsystem-to-subsystem and external boundary interfaces for **ATMOS-3U** in fulfillment of requirement `INT-003` prior to Phase 3 mechanical packaging freeze. Interfaces are classified into **Mechanical (`M`)**, **Electrical (`E`)**, **Thermal (`T`)**, **Data (`D`)**, **Optical (`O`)**, and **RF (`RF`)**.

---

## 2. N2 Interface Matrix Summary

| Source \ Target | Structure | EPS | Thermal | ADCS | OBC | Comms | Payload | Integration | Deployer/LV | Ground |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Structure** | `SELF` | `M+T` | `M+T` | `M+T` | `M+T` | `M+T` | `M+T+O` | `M` | `M` | — |
| **EPS** | `M+E` | `SELF` | `T+D` | `E+D` | `E+D` | `E+D` | `E+D` | `E+D` | `M+E` | — |
| **Thermal** | `T` | `T` | `SELF` | `T` | `T` | `T` | `T` | `T` | — | — |
| **ADCS** | `M` | `E` | `T` | `SELF` | `D` | `D` | `D(point)` | `M` | — | — |
| **OBC** | `M` | `E+D` | `T+D` | `D` | `SELF` | `D` | `D` | `D+E` | — | `D(via COM)` |
| **Comms** | `M` | `E` | `T` | `D` | `D` | `SELF` | `D(relay)` | `M` | — | `RF` |
| **Payload** | `M+O` | `E` | `T` | `D(att)` | `D` | `D(relay)` | `SELF` | `M+E` | — | — |
| **Integration** | `M` | `E+D` | `T` | `M` | `E+D` | `M` | `M+E` | `SELF` | `M+E` | `E(GSE)` |
| **Deployer/LV** | `M` | `E(inh)` | — | — | — | — | — | `M+E` | `SELF` | — |
| **Ground** | — | — | — | — | `D(cmd)` | `RF` | — | — | `E(GSE)` | `SELF` |

---

## 3. Critical Cross-Subsystem Interfaces Requiring Phase 3 CAD/Analysis Verification

1. **`IF-001` & `IF-002` (Deployer ↔ Structure/EPS):** Four hard-anodized corner rails (`100.0 × 100.0 × 340.5 ± 0.3 mm`), `≤ 6.5 mm` protrusion zone, and `≥ 3` independent deployment inhibits (`SYS-001`, `STR-001`, `EPS-004`).
2. **`IF-004`, `IF-017`, `IF-018` (Nadir Optical Clearance):** Deployed UHF antennas and dual 3U solar wings must remain outside the `≥ 30°` full-cone nadir radiometer FOV (`PAY-003`) while stowed wings remain within the `6.5 mm` deployer envelope (`SYS-001`).
3. **`IF-007` (EPS/OBC ↔ Comms Hold-Off):** Hard-wired/firmware timers enforcing `≥ 30 min` deployable release delay and `≥ 45 min` RF silence after deployment switch actuation (`COM-003`).
4. **`IF-009` & `IF-010` (Thermal Coupling):** Battery pack thermal isolation + survival heater capability for `0 °C` charge floor (`THM-002`) and conductive/radiative stabilization for radiometer detector drift (`≤ 1.0 °C/min`, `THM-003`).
5. **`IF-013`, `IF-014`, `IF-015` (Data & RF Pipeline):** Payload/OBC `≤ 100 ms` timestamp sync (`OBC-003`), `≥ 4.0 GB` NVM buffering (`OBC-002`), and dual-band UHF/S-band downlink (`COM-001`, `COM-002`).
6. **`IF-016` (External GSE Port):** Umbilical battery charge and OBC checkout access through deployer side window without disassembly (`INT-002`).
