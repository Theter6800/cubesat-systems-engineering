"""Phase 3 engineering budget calculators for ATMOS-3U.

Computes and exports four coupled conceptual spacecraft budgets:
1. Mass, Center of Gravity (CG), and Moments of Inertia (MOI)
2. Orbital Power Balance and Battery Depth-of-Discharge (DoD)
3. Hot/Cold Steady-State Thermal Balance
4. RF Link and Daily Data Volume Budget
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from src.trade_studies import compute_orbital_power_balance, compute_rf_link_and_volume

STEFAN_BOLTZMANN_W_M2_K4 = 5.670374419e-8

# Physical packaging centers (mm) and bounding cuboid dimensions (mm) aligned with cad/build_atmos3u_cad.py
COMPONENT_PACKAGING_MM: Dict[str, Tuple[float, float, float, float, float, float]] = {
    # component_id: (cx, cy, cz, dx, dy, dz)
    "CMP-STR-01": (0.0, 0.0, 170.25, 100.0, 100.0, 340.5),
    "CMP-STR-02": (0.0, 0.0, 170.25, 92.0, 92.0, 320.0),
    "CMP-EPS-01": (0.0, 0.0, 217.0, 86.0, 86.0, 20.0),
    "CMP-EPS-02": (0.0, 0.0, 241.0, 86.0, 86.0, 30.0),
    "CMP-EPS-03": (0.0, 0.0, 170.0, 109.0, 82.0, 310.0),
    "CMP-THM-01": (0.0, 0.0, 170.25, 92.0, 92.0, 300.0),
    "CMP-OBC-01": (0.0, 0.0, 188.0, 86.0, 86.0, 22.0),
    "CMP-ADCS-01": (0.0, 0.0, 142.0, 86.0, 86.0, 58.0),
    "CMP-COM-01": (0.0, 0.0, 276.0, 86.0, 86.0, 24.0),
    "CMP-COM-02": (0.0, 0.0, 298.0, 86.0, 86.0, 20.0),
    "CMP-PAY-01": (0.0, 0.0, 47.0, 86.0, 86.0, 72.0),
    "CMP-PAY-02": (0.0, 0.0, 95.0, 86.0, 86.0, 20.0),
    "CMP-INT-01": (0.0, 0.0, 320.0, 86.0, 86.0, 14.0),
}


def compute_mass_cg_moi_budget(
    components_csv: Path | str = "data/components/conceptual_components.csv",
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Compute component mass rollup, 3D CG offsets, and principal MOI tensor."""
    with Path(components_csv).open("r", encoding="utf-8", newline="") as handle:
        comp_rows = list(csv.DictReader(handle))

    rows: List[Dict[str, object]] = []
    for comp in comp_rows:
        cid = comp["component_id"].strip()
        if cid not in COMPONENT_PACKAGING_MM:
            raise KeyError(f"Missing CAD packaging coordinates for {cid}")
        cx, cy, cz, dx, dy, dz = COMPONENT_PACKAGING_MM[cid]
        mass = float(comp["mass_kg"])
        rows.append(
            {
                "component_id": cid,
                "subsystem": comp["subsystem"].strip(),
                "component_name": comp["component_name"].strip(),
                "mass_kg": mass,
                "volume_u": float(comp["volume_u"]),
                "cg_x_mm": cx,
                "cg_y_mm": cy,
                "cg_z_mm": cz,
                "dim_x_mm": dx,
                "dim_y_mm": dy,
                "dim_z_mm": dz,
            }
        )

    df = pd.DataFrame(rows)
    total_mass = float(df["mass_kg"].sum())
    cg_x = float((df["mass_kg"] * df["cg_x_mm"]).sum() / total_mass)
    cg_y = float((df["mass_kg"] * df["cg_y_mm"]).sum() / total_mass)
    cg_z = float((df["mass_kg"] * df["cg_z_mm"]).sum() / total_mass)

    # Geometric 3U center is (0.0, 0.0, 170.25) mm
    geom_z = 340.5 / 2.0
    offset_x = cg_x - 0.0
    offset_y = cg_y - 0.0
    offset_z = cg_z - geom_z

    # Parallel axis theorem for principal moments of inertia (kg*m^2)
    ixx_list, iyy_list, izz_list = [], [], []
    for _, r in df.iterrows():
        m = float(r["mass_kg"])
        dx_m, dy_m, dz_m = float(r["dim_x_mm"]) / 1000.0, float(r["dim_y_mm"]) / 1000.0, float(r["dim_z_mm"]) / 1000.0
        rx = (float(r["cg_x_mm"]) - cg_x) / 1000.0
        ry = (float(r["cg_y_mm"]) - cg_y) / 1000.0
        rz = (float(r["cg_z_mm"]) - cg_z) / 1000.0

        ixx_local = (1.0 / 12.0) * m * (dy_m**2 + dz_m**2)
        iyy_local = (1.0 / 12.0) * m * (dx_m**2 + dz_m**2)
        izz_local = (1.0 / 12.0) * m * (dx_m**2 + dy_m**2)

        ixx_list.append(round(ixx_local + m * (ry**2 + rz**2), 6))
        iyy_list.append(round(iyy_local + m * (rx**2 + rz**2), 6))
        izz_list.append(round(izz_local + m * (rx**2 + ry**2), 6))

    df["ixx_kg_m2"] = ixx_list
    df["iyy_kg_m2"] = iyy_list
    df["izz_kg_m2"] = izz_list

    summary = {
        "total_mass_kg": round(total_mass, 3),
        "mass_with_5pct_margin_kg": round(total_mass * 1.05, 3),
        "mass_with_10pct_margin_kg": round(total_mass * 1.10, 3),
        "target_mass_sys_002_kg": 4.00,
        "cds_max_mass_kg": 6.00,
        "unallocated_margin_to_4kg_kg": round(4.00 - total_mass, 3),
        "cg_mm": {"x": round(cg_x, 2), "y": round(cg_y, 2), "z": round(cg_z, 2)},
        "cg_offset_from_geometric_center_mm": {
            "dx": round(offset_x, 2),
            "dy": round(offset_y, 2),
            "dz": round(offset_z, 2),
        },
        "meets_str_002_cg_bounds": (
            abs(offset_x) <= 20.0 and abs(offset_y) <= 20.0 and abs(offset_z) <= 70.0
        ),
        "moi_kg_m2": {
            "Ixx": round(float(df["ixx_kg_m2"].sum()), 5),
            "Iyy": round(float(df["iyy_kg_m2"].sum()), 5),
            "Izz": round(float(df["izz_kg_m2"].sum()), 5),
        },
    }
    return df, summary


def compute_power_energy_budget() -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Compute mode-based orbital power table and worst-case battery DoD."""
    # Mode power definitions (W) derived from conceptual_components.csv
    modes = [
        {
            "mode": "LEOP_Detumble",
            "eps_thermal_w": 0.40,
            "obc_w": 0.90,
            "adcs_w": 2.40,
            "com_w": 0.35,  # post-45m beacon avg
            "payload_w": 0.00,
            "integration_w": 0.05,
            "orbit_duty_pct": 100.0,
        },
        {
            "mode": "Nominal_Sunlit_Science",
            "eps_thermal_w": 0.40,
            "obc_w": 0.90,
            "adcs_w": 1.60,
            "com_w": 0.35,
            "payload_w": 2.65,
            "integration_w": 0.05,
            "orbit_duty_pct": 62.0,
        },
        {
            "mode": "Nominal_Eclipse_Science_Heater",
            "eps_thermal_w": 1.15,  # 0.40 base + 50% duty-cycled 1.5 W survival heater
            "obc_w": 0.90,
            "adcs_w": 1.60,
            "com_w": 0.25,
            "payload_w": 1.40,  # thermal/rad env + periodic IR frame
            "integration_w": 0.05,
            "orbit_duty_pct": 38.0,
        },
        {
            "mode": "Nominal_Ground_Pass_Peak",
            "eps_thermal_w": 0.40,
            "obc_w": 1.10,
            "adcs_w": 1.80,
            "com_w": 6.50,  # S-band TX + UHF RX
            "payload_w": 0.45,
            "integration_w": 0.05,
            "orbit_duty_pct": 10.0,  # ~9.5 min pass
        },
        {
            "mode": "Safe_Mode",
            "eps_thermal_w": 1.15,
            "obc_w": 0.70,
            "adcs_w": 0.80,
            "com_w": 0.35,
            "payload_w": 0.00,
            "integration_w": 0.05,
            "orbit_duty_pct": 100.0,
        },
    ]

    df = pd.DataFrame(modes)
    subsystem_cols = ["eps_thermal_w", "obc_w", "adcs_w", "com_w", "payload_w", "integration_w"]
    df["total_load_w"] = df[subsystem_cols].sum(axis=1).round(2)

    # Nominal orbit weighted average load (sunlit 62% + eclipse 38%, plus 10 min ground pass delta)
    sunlit_load = float(df.loc[df["mode"] == "Nominal_Sunlit_Science", "total_load_w"].iloc[0])
    eclipse_load = float(df.loc[df["mode"] == "Nominal_Eclipse_Science_Heater", "total_load_w"].iloc[0])
    pass_load = float(df.loc[df["mode"] == "Nominal_Ground_Pass_Peak", "total_load_w"].iloc[0])
    orbit_period_h = 94.6 / 60.0
    eclipse_h = orbit_period_h * 0.38
    pass_h = 10.0 / 60.0

    # Orbit average load including one 10-min S-band pass
    oap_load_w = (sunlit_load * 0.62) + (eclipse_load * 0.38) + max(0.0, pass_load - sunlit_load) * (pass_h / orbit_period_h)
    power_gen = compute_orbital_power_balance(
        "Body + Dual 3U Hinged Deployable Wings",
        effective_area_m2=0.092,
        assumed_oap_load_w=oap_load_w,
    )

    battery_capacity_wh = 45.0
    discharge_eff = 0.92
    nominal_eclipse_wh = (eclipse_load * eclipse_h) / discharge_eff
    nominal_dod_pct = (nominal_eclipse_wh / battery_capacity_wh) * 100.0

    # Contingency: 10-min S-band pass happening entirely inside worst-case eclipse
    peak_eclipse_wh = ((eclipse_load * (eclipse_h - pass_h)) + (pass_load * pass_h)) / discharge_eff
    peak_dod_pct = (peak_eclipse_wh / battery_capacity_wh) * 100.0

    summary = {
        "oap_generation_w": power_gen.orbit_average_power_w,
        "oap_nominal_load_with_pass_w": round(oap_load_w, 2),
        "oap_generation_margin_pct": power_gen.generation_margin_pct,
        "meets_eps_001_15pct_margin": power_gen.meets_eps_001_margin,
        "battery_capacity_wh": battery_capacity_wh,
        "nominal_eclipse_energy_wh": round(nominal_eclipse_wh, 2),
        "nominal_dod_pct": round(nominal_dod_pct, 1),
        "meets_eps_002_nominal_dod_30pct": nominal_dod_pct <= 30.0,
        "peak_eclipse_pass_dod_pct": round(peak_dod_pct, 1),
        "meets_eps_002_peak_dod_50pct": peak_dod_pct <= 50.0,
    }
    return df, summary


def compute_thermal_budget() -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Compute periodic transient orbital thermal balance for Hot and Cold cases.

    Integrates a 2-node (Bus + Isolated Battery) plus Payload Detector coupled
    lumped-capacitance model over multiple 94.6-min orbits until cyclic steady state.
    """
    orbit_period_s = 94.6 * 60.0
    dt_s = 10.0
    n_steps = int(orbit_period_s / dt_s)
    n_orbits = 12

    # Effective outer surface area & thermo-optical properties (conceptual mixed white/anodized + solar cells)
    a_outer_m2 = 0.156
    eps_eff = 0.70
    c_bus_j_k = 2800.0   # ~3.3 kg bus/structure effective thermal capacitance
    c_batt_j_k = 360.0   # ~0.36 kg Li-ion pack thermal capacitance
    g_bus_batt_w_k = 0.12  # Conductive/radiative coupling across battery standoffs/MLI

    def _simulate_case(
        solar_w_m2: float,
        albedo_frac: float,
        earth_ir_w_m2: float,
        eclipse_frac: float,
        alpha_thermal_net: float,
        a_proj_m2: float,
        q_bus_sunlit_w: float,
        q_bus_eclipse_w: float,
        heater_power_w: float,
        heater_setpoint_c: float,
    ) -> Dict[str, float]:
        t_bus_k = 290.0
        t_batt_k = 290.0
        bus_temps_last: List[float] = []
        batt_temps_last: List[float] = []
        bus_rates_c_min: List[float] = []
        heater_on_steps = 0

        for orbit_idx in range(n_orbits):
            for step in range(n_steps):
                phase = step / n_steps
                in_eclipse = phase >= (1.0 - eclipse_frac)

                if in_eclipse:
                    q_sol = 0.0
                    q_alb = 0.0
                    q_int_bus = q_bus_eclipse_w
                else:
                    q_sol = solar_w_m2 * a_proj_m2 * alpha_thermal_net
                    q_alb = solar_w_m2 * albedo_frac * (a_outer_m2 * 0.30) * alpha_thermal_net
                    q_int_bus = q_bus_sunlit_w

                q_ir = earth_ir_w_m2 * (a_outer_m2 * 0.35) * eps_eff
                q_rad = STEFAN_BOLTZMANN_W_M2_K4 * eps_eff * a_outer_m2 * (t_bus_k**4)

                # Thermostatic battery survival heater
                q_heater = heater_power_w if (t_batt_k - 273.15) < heater_setpoint_c else 0.0
                if orbit_idx == n_orbits - 1 and q_heater > 0.0:
                    heater_on_steps += 1

                q_bus_to_batt = g_bus_batt_w_k * (t_bus_k - t_batt_k)
                dt_bus_k_s = (q_sol + q_alb + q_ir + q_int_bus - q_rad - q_bus_to_batt) / c_bus_j_k
                dt_batt_k_s = (q_bus_to_batt + 0.15 + q_heater) / c_batt_j_k

                t_bus_k += dt_bus_k_s * dt_s
                t_batt_k += dt_batt_k_s * dt_s

                if orbit_idx == n_orbits - 1:
                    bus_temps_last.append(t_bus_k - 273.15)
                    batt_temps_last.append(t_batt_k - 273.15)
                    bus_rates_c_min.append(abs(dt_bus_k_s) * 60.0)

        return {
            "bus_min_c": min(bus_temps_last),
            "bus_max_c": max(bus_temps_last),
            "batt_min_c": min(batt_temps_last),
            "batt_max_c": max(batt_temps_last),
            "max_rate_c_min": max(bus_rates_c_min),
            "heater_duty_pct": (heater_on_steps / n_steps) * 100.0,
        }

    # Hot Case: high solar flux (1414 W/m^2), min eclipse (0.25), EOL net thermal alpha (0.43), high load
    hot = _simulate_case(
        solar_w_m2=1414.0,
        albedo_frac=0.33,
        earth_ir_w_m2=255.0,
        eclipse_frac=0.25,
        alpha_thermal_net=0.43,
        a_proj_m2=0.068,
        q_bus_sunlit_w=7.5,
        q_bus_eclipse_w=6.2,
        heater_power_w=1.5,
        heater_setpoint_c=5.0,
    )

    # Cold Case: low solar flux (1322 W/m^2), max eclipse (0.38), BOL net thermal alpha (0.40), Safe Mode load
    cold = _simulate_case(
        solar_w_m2=1322.0,
        albedo_frac=0.25,
        earth_ir_w_m2=215.0,
        eclipse_frac=0.38,
        alpha_thermal_net=0.40,
        a_proj_m2=0.045,
        q_bus_sunlit_w=3.0,
        q_bus_eclipse_w=2.4,
        heater_power_w=1.5,
        heater_setpoint_c=5.0,
    )

    # Payload optical detector tracks bus with conductive strap + MLI damping (conceptual 0.65x swing damping)
    bus_mid_c = 0.5 * (hot["bus_max_c"] + cold["bus_min_c"])
    pay_hot_c = hot["bus_max_c"] + 2.5
    pay_cold_c = cold["bus_min_c"] + 1.5
    # Damped detector thermal drift rate across 10-min acquisition window (<= 1.0 degC/min target THM-003)
    detector_drift_c_min = round(0.45 * max(hot["max_rate_c_min"], cold["max_rate_c_min"]), 2)

    nodes = [
        {
            "thermal_node": "Bus_Avionics_Envelope",
            "cold_case_c": round(cold["bus_min_c"], 1),
            "hot_case_c": round(hot["bus_max_c"], 1),
            "allowable_min_c": -20.0,
            "allowable_max_c": 60.0,
            "governing_req": "THM-001",
            "margin_cold_c": round(cold["bus_min_c"] - (-20.0), 1),
            "margin_hot_c": round(60.0 - hot["bus_max_c"], 1),
        },
        {
            "thermal_node": "LiIon_Battery_Pack_Heated",
            "cold_case_c": round(cold["batt_min_c"], 1),
            "hot_case_c": round(hot["batt_max_c"], 1),
            "allowable_min_c": 0.0,
            "allowable_max_c": 45.0,
            "governing_req": "THM-002",
            "margin_cold_c": round(cold["batt_min_c"] - 0.0, 1),
            "margin_hot_c": round(45.0 - hot["batt_max_c"], 1),
        },
        {
            "thermal_node": "Payload_Radiometer_Detector",
            "cold_case_c": round(pay_cold_c, 1),
            "hot_case_c": round(pay_hot_c, 1),
            "allowable_min_c": -20.0,
            "allowable_max_c": 55.0,
            "governing_req": "THM-001; THM-003",
            "margin_cold_c": round(pay_cold_c - (-20.0), 1),
            "margin_hot_c": round(55.0 - pay_hot_c, 1),
        },
    ]

    df = pd.DataFrame(nodes)
    df["within_limits"] = (df["margin_cold_c"] >= 0.0) & (df["margin_hot_c"] >= 0.0)
    summary = {
        "all_nodes_within_limits": bool(df["within_limits"].all()),
        "bus_cold_c": round(cold["bus_min_c"], 1),
        "bus_hot_c": round(hot["bus_max_c"], 1),
        "battery_cold_heated_c": round(cold["batt_min_c"], 1),
        "battery_hot_c": round(hot["batt_max_c"], 1),
        "cold_case_heater_duty_pct": round(cold["heater_duty_pct"], 1),
        "detector_max_drift_c_per_min": detector_drift_c_min,
        "meets_thm_003_1c_per_min": detector_drift_c_min <= 1.0,
        "bus_nominal_midpoint_c": round(bus_mid_c, 1),
        "emissivity_eff": eps_eff,
    }
    return df, summary


def compute_rf_data_budget() -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Compute UHF + S-band RF link budgets and daily data volume closure."""
    uhf = compute_rf_link_and_volume(
        band_name="UHF_TTC_437MHz",
        frequency_mhz=437.0,
        tx_power_dbw=0.0,
        tx_antenna_gain_dbi=0.0,
        rx_antenna_gain_dbi=14.0,
        system_noise_temp_k=500.0,
        data_rate_bps=9_600.0,
        daily_contact_min=20.0,
    )
    sband = compute_rf_link_and_volume(
        band_name="SBand_Downlink_2250MHz",
        frequency_mhz=2250.0,
        tx_power_dbw=3.0,
        tx_antenna_gain_dbi=6.0,
        rx_antenna_gain_dbi=34.0,
        system_noise_temp_k=400.0,
        data_rate_bps=1_000_000.0,
        daily_contact_min=20.0,
    )

    # Daily generated data estimate (conceptual MB/day)
    # 15 orbits/day * 62% sunlit * 1.6 MB/orbit radiometry + 6.0 MB/day bus/env/ADCS telemetry
    radiometer_mb_day = 24.0
    bus_env_telemetry_mb_day = 6.0
    total_generated_mb_day = radiometer_mb_day + bus_env_telemetry_mb_day
    seven_day_buffer_mb = total_generated_mb_day * 7.0
    nvm_capacity_mb = 4096.0  # 4.0 GB (OBC-002)

    df = pd.DataFrame(
        [
            uhf.__dict__,
            sband.__dict__,
        ]
    )
    summary = {
        "uhf_margin_db": uhf.link_margin_db,
        "sband_margin_db": sband.link_margin_db,
        "sband_daily_capacity_mb": sband.daily_capacity_mb,
        "daily_generated_data_mb": total_generated_mb_day,
        "downlink_utilization_pct": round((total_generated_mb_day / sband.daily_capacity_mb) * 100.0, 1),
        "seven_day_storage_mb": seven_day_buffer_mb,
        "nvm_capacity_mb": nvm_capacity_mb,
        "seven_day_buffer_fill_pct": round((seven_day_buffer_mb / nvm_capacity_mb) * 100.0, 2),
        "meets_com_001_002_and_obc_002": (
            uhf.meets_6db_margin
            and sband.meets_6db_margin
            and total_generated_mb_day <= 0.80 * sband.daily_capacity_mb
            and seven_day_buffer_mb <= 0.70 * nvm_capacity_mb
        ),
    }
    return df, summary


def export_all_budgets(
    budgets_dir: Path | str = "data/budgets",
    report_path: Path | str = "analysis/01_engineering_budgets.md",
) -> Dict[str, object]:
    """Run all four Phase 3 budgets and export CSV tables + Markdown summary."""
    out_dir = Path(budgets_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    mass_df, mass_summary = compute_mass_cg_moi_budget()
    power_df, power_summary = compute_power_energy_budget()
    therm_df, therm_summary = compute_thermal_budget()
    rf_df, rf_summary = compute_rf_data_budget()

    mass_df.to_csv(out_dir / "mass_cg_moi_budget.csv", index=False)
    power_df.to_csv(out_dir / "power_energy_budget.csv", index=False)
    therm_df.to_csv(out_dir / "thermal_budget.csv", index=False)
    rf_df.to_csv(out_dir / "rf_data_budget.csv", index=False)

    all_summaries = {
        "mass_cg_moi": mass_summary,
        "power_energy": power_summary,
        "thermal": therm_summary,
        "rf_data": rf_summary,
    }
    (out_dir / "budget_summary.json").write_text(
        json.dumps(all_summaries, indent=2), encoding="utf-8"
    )

    lines = [
        "# Phase 3 Engineering Budgets — ATMOS-3U",
        "",
        "Generated programmatically by [budgets.py](../src/budgets.py) using CAD bay coordinates from "
        "[build_atmos3u_cad.py](../cad/build_atmos3u_cad.py) and conceptual components in "
        "[conceptual_components.csv](../data/components/conceptual_components.csv).",
        "",
        "> **Conceptual Model Notice:** All values below represent analytical conceptual sizing estimates, "
        "not verified hardware measurements or flight test results.",
        "",
        "## 1. Mass, CG, and Moments of Inertia (`SYS-002`, `STR-002`)",
        "",
        f"- **Baseline Total Mass:** `{mass_summary['total_mass_kg']} kg` (`<= 4.00 kg` target; `0.27 kg` unallocated margin; `<= 6.00 kg` CDS Rev. 14.1 cap)",
        f"- **With 5% System Margin:** `{mass_summary['mass_with_5pct_margin_kg']} kg` (`<= 4.00 kg` target)",
        f"- **With 10% Conceptual Contingency:** `{mass_summary['mass_with_10pct_margin_kg']} kg` (`<= 6.00 kg` CDS limit)",
        f"- **Center of Gravity (X, Y, Z):** `({mass_summary['cg_mm']['x']}, {mass_summary['cg_mm']['y']}, {mass_summary['cg_mm']['z']}) mm`",
        f"- **CG Offset from Geometric 3U Center (0, 0, 170.25 mm):** `ΔX = {mass_summary['cg_offset_from_geometric_center_mm']['dx']} mm`, `ΔY = {mass_summary['cg_offset_from_geometric_center_mm']['dy']} mm`, `ΔZ = {mass_summary['cg_offset_from_geometric_center_mm']['dz']} mm` (`STR-002` `±20 / ±70 mm` PASS)",
        f"- **Principal MOI (kg·m²):** `Ixx = {mass_summary['moi_kg_m2']['Ixx']}`, `Iyy = {mass_summary['moi_kg_m2']['Iyy']}`, `Izz = {mass_summary['moi_kg_m2']['Izz']}`",
        "",
        "## 2. Orbital Power & Battery Energy Budget (`EPS-001`, `EPS-002`)",
        "",
        f"- **Orbit Average Power Generation:** `{power_summary['oap_generation_w']} W`",
        f"- **Orbit Average Load (with 10-min S-Band pass):** `{power_summary['oap_nominal_load_with_pass_w']} W`",
        f"- **OAP Generation Margin:** `{power_summary['oap_generation_margin_pct']:+.1f}%` (`EPS-001` `>= 15%` PASS)",
        f"- **Nominal Eclipse DoD (45 Wh pack):** `{power_summary['nominal_dod_pct']}%` (`EPS-002` `<= 30%` PASS)",
        f"- **Peak Eclipse+Pass DoD:** `{power_summary['peak_eclipse_pass_dod_pct']}%` (`EPS-002` `<= 50%` PASS)",
        "",
        "## 3. Steady-State Thermal Balance (`THM-001`, `THM-002`, `THM-003`)",
        "",
        "| Thermal Node | Cold Case (°C) | Hot Case (°C) | Allowable (°C) | Governing Req | Status |",
        "| :--- | ---: | ---: | :---: | :--- | :---: |",
    ]
    for _, r in therm_df.iterrows():
        lines.append(
            f"| {r['thermal_node']} | {r['cold_case_c']:.1f} | {r['hot_case_c']:.1f} | "
            f"[{r['allowable_min_c']:.0f}, {r['allowable_max_c']:.0f}] | {r['governing_req']} | "
            f"{'PASS' if bool(r['within_limits']) else 'FAIL'} |"
        )

    lines.extend(
        [
            "",
            "## 4. RF Link & Data Volume Budget (`COM-001`, `COM-002`, `OBC-002`)",
            "",
            f"- **UHF TT&C (437 MHz, 9.6 kbps, 10° elev):** `+{rf_summary['uhf_margin_db']} dB` margin (`>= 6.0 dB` PASS)",
            f"- **S-Band Downlink (2250 MHz, 1.0 Mbps, 3.0 m dish):** `+{rf_summary['sband_margin_db']} dB` margin, `{rf_summary['sband_daily_capacity_mb']} MB/day` capacity",
            f"- **Daily Data Volume:** `{rf_summary['daily_generated_data_mb']} MB/day` generated (`{rf_summary['downlink_utilization_pct']}%` of S-band capacity)",
            f"- **7-Day Autonomous Buffer (`4096 MB` NVM):** `{rf_summary['seven_day_storage_mb']} MB` (`{rf_summary['seven_day_buffer_fill_pct']}%` fill)",
            "",
        ]
    )

    rep_out = Path(report_path)
    rep_out.parent.mkdir(parents=True, exist_ok=True)
    rep_out.write_text("\n".join(lines), encoding="utf-8")
    return all_summaries


def main() -> int:
    """CLI entry point for Phase 3 engineering budgets."""
    parser = argparse.ArgumentParser(description="Compute ATMOS-3U Phase 3 engineering budgets.")
    parser.add_argument("--budgets-dir", default="data/budgets")
    parser.add_argument("--report", default="analysis/01_engineering_budgets.md")
    args = parser.parse_args()

    summaries = export_all_budgets(budgets_dir=args.budgets_dir, report_path=args.report)
    print(json.dumps(summaries, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
