"""Quantitative Phase 2 engineering trade-off models for ATMOS-3U.

All physical inputs and component attributes are explicit conceptual assumptions
and standard orbital/RF formulas used to rank subsystem architecture alternatives
against Phase 1 requirements.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

SOLAR_CONSTANT_W_M2 = 1361.0
EARTH_RADIUS_KM = 6371.0
SPEED_OF_LIGHT_M_S = 299_792_458.0
BOLTZMANN_DBW_K_HZ = -228.6


@dataclass(frozen=True)
class OrbitalPowerResult:
    """Conceptual orbital average power (OAP) and margin calculation result."""

    option_name: str
    effective_area_m2: float
    sunlit_power_w: float
    orbit_average_power_w: float
    assumed_oap_load_w: float
    generation_margin_pct: float
    meets_eps_001_margin: bool


@dataclass(frozen=True)
class RfLinkResult:
    """Conceptual Friis free-space link budget and daily capacity estimate."""

    band_name: str
    frequency_mhz: float
    slant_range_km: float
    fspl_db: float
    data_rate_bps: float
    eb_n0_db: float
    required_eb_n0_db: float
    link_margin_db: float
    daily_capacity_mb: float
    meets_6db_margin: bool


@dataclass(frozen=True)
class TradeCriterion:
    """Single weighted evaluation criterion for a trade study."""

    name: str
    weight: float


@dataclass(frozen=True)
class TradeOption:
    """Candidate architecture option with 1-10 scores per criterion."""

    option_id: str
    option_name: str
    scores: Dict[str, float]
    rationale: str


def compute_slant_range_km(
    altitude_km: float = 500.0, elevation_deg: float = 10.0
) -> float:
    """Compute geometric satellite-to-ground slant range in kilometers."""
    r_e = EARTH_RADIUS_KM
    eps = math.radians(elevation_deg)
    return math.sqrt((r_e + altitude_km) ** 2 - (r_e * math.cos(eps)) ** 2) - r_e * math.sin(eps)


def compute_orbital_power_balance(
    option_name: str,
    effective_area_m2: float,
    assumed_oap_load_w: float = 5.5,
    eclipse_fraction: float = 0.38,
    cell_efficiency: float = 0.28,
    packing_factor: float = 0.75,
    combined_derating: float = 0.78,
    eps_path_efficiency: float = 0.88,
) -> OrbitalPowerResult:
    """Compute conceptual Orbit Average Power (OAP) and generation margin."""
    sunlit_fraction = 1.0 - eclipse_fraction
    raw_sunlit_w = (
        SOLAR_CONSTANT_W_M2
        * effective_area_m2
        * cell_efficiency
        * packing_factor
        * combined_derating
    )
    oap_w = raw_sunlit_w * sunlit_fraction * eps_path_efficiency
    margin_pct = ((oap_w / assumed_oap_load_w) - 1.0) * 100.0
    return OrbitalPowerResult(
        option_name=option_name,
        effective_area_m2=round(effective_area_m2, 4),
        sunlit_power_w=round(raw_sunlit_w, 2),
        orbit_average_power_w=round(oap_w, 2),
        assumed_oap_load_w=round(assumed_oap_load_w, 2),
        generation_margin_pct=round(margin_pct, 1),
        meets_eps_001_margin=margin_pct >= 15.0,
    )


def compute_rf_link_and_volume(
    band_name: str,
    frequency_mhz: float,
    tx_power_dbw: float,
    tx_antenna_gain_dbi: float,
    rx_antenna_gain_dbi: float,
    system_noise_temp_k: float,
    data_rate_bps: float,
    daily_contact_min: float = 20.0,
    altitude_km: float = 500.0,
    elevation_deg: float = 10.0,
    misc_losses_db: float = 3.0,
    required_eb_n0_db: float = 10.5,
) -> RfLinkResult:
    """Compute conceptual Friis downlink Eb/N0 margin and daily data capacity."""
    slant_km = compute_slant_range_km(altitude_km=altitude_km, elevation_deg=elevation_deg)
    slant_m = slant_km * 1000.0
    wavelength_m = SPEED_OF_LIGHT_M_S / (frequency_mhz * 1e6)
    fspl_db = 20.0 * math.log10((4.0 * math.pi * slant_m) / wavelength_m)

    eirp_dbw = tx_power_dbw + tx_antenna_gain_dbi
    rx_power_dbw = eirp_dbw - fspl_db - misc_losses_db + rx_antenna_gain_dbi
    n0_dbw_hz = BOLTZMANN_DBW_K_HZ + 10.0 * math.log10(system_noise_temp_k)
    c_n0_db_hz = rx_power_dbw - n0_dbw_hz
    eb_n0_db = c_n0_db_hz - 10.0 * math.log10(data_rate_bps)
    margin_db = eb_n0_db - required_eb_n0_db

    daily_bits = data_rate_bps * (daily_contact_min * 60.0)
    daily_mb = daily_bits / (8.0 * 1e6)

    return RfLinkResult(
        band_name=band_name,
        frequency_mhz=frequency_mhz,
        slant_range_km=round(slant_km, 1),
        fspl_db=round(fspl_db, 2),
        data_rate_bps=data_rate_bps,
        eb_n0_db=round(eb_n0_db, 2),
        required_eb_n0_db=required_eb_n0_db,
        link_margin_db=round(margin_db, 2),
        daily_capacity_mb=round(daily_mb, 2),
        meets_6db_margin=margin_db >= 6.0,
    )


def evaluate_trade_study(
    trade_id: str,
    title: str,
    criteria: Sequence[TradeCriterion],
    options: Sequence[TradeOption],
) -> pd.DataFrame:
    """Evaluate a weighted multi-criteria trade study and return a ranked DataFrame."""
    weight_sum = sum(c.weight for c in criteria)
    if not np.isclose(weight_sum, 1.0, atol=1e-6):
        raise ValueError(f"Criteria weights for {trade_id} must sum to 1.0 (got {weight_sum}).")

    rows: List[Dict[str, object]] = []
    for opt in options:
        weighted_total = 0.0
        row: Dict[str, object] = {
            "trade_id": trade_id,
            "trade_title": title,
            "option_id": opt.option_id,
            "option_name": opt.option_name,
        }
        for criterion in criteria:
            if criterion.name not in opt.scores:
                raise KeyError(f"Missing score for '{criterion.name}' in option {opt.option_id}")
            score = float(opt.scores[criterion.name])
            if not 0.0 <= score <= 10.0:
                raise ValueError(f"Score out of [0, 10] bounds for {opt.option_id}: {score}")
            weighted_total += score * criterion.weight
            row[f"score_{criterion.name}"] = score
        row["weighted_score"] = round(weighted_total, 3)
        row["rationale"] = opt.rationale
        rows.append(row)

    df = pd.DataFrame(rows).sort_values("weighted_score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    df["selected"] = df["rank"] == 1
    return df


def run_all_phase2_trade_studies() -> Dict[str, object]:
    """Execute all four ATMOS-3U Phase 2 trade studies and analytical checks."""
    # 1. Analytical EPS Power Check
    eps_models = [
        compute_orbital_power_balance("Body-Mounted 3U Fixed Only", effective_area_m2=0.028),
        compute_orbital_power_balance("Body + Dual 3U Hinged Deployable Wings", effective_area_m2=0.092),
        compute_orbital_power_balance("4-Wing Gimballed Deployables", effective_area_m2=0.150),
    ]

    # 2. Analytical RF Link & Data Volume Check
    rf_models = [
        compute_rf_link_and_volume(
            band_name="UHF TT&C (437 MHz, 9.6 kbps)",
            frequency_mhz=437.0,
            tx_power_dbw=0.0,          # 1.0 W conceptual RF
            tx_antenna_gain_dbi=0.0,   # Near-omni dipole
            rx_antenna_gain_dbi=14.0,  # Conceptual ground Yagi
            system_noise_temp_k=500.0,
            data_rate_bps=9_600.0,
            daily_contact_min=20.0,
        ),
        compute_rf_link_and_volume(
            band_name="S-Band Downlink (2250 MHz, 1.0 Mbps)",
            frequency_mhz=2250.0,
            tx_power_dbw=3.0,          # 2.0 W conceptual RF
            tx_antenna_gain_dbi=6.0,   # S-band patch
            rx_antenna_gain_dbi=34.0,  # Conceptual 3.0 m S-band ground dish (~34.4 dBi @ 55% eff)
            system_noise_temp_k=400.0,
            data_rate_bps=1_000_000.0,
            daily_contact_min=20.0,
        ),
    ]

    # 3. Weighted Trade Matrices
    eps_trade = evaluate_trade_study(
        trade_id="TRD-EPS-01",
        title="EPS Solar Array Architecture",
        criteria=[
            TradeCriterion("power_margin", 0.35),
            TradeCriterion("mechanical_simplicity", 0.25),
            TradeCriterion("mass_and_volume", 0.20),
            TradeCriterion("fov_compatibility", 0.20),
        ],
        options=[
            TradeOption(
                "EPS-OPT-A",
                "Body-Mounted 3U Fixed Only",
                {"power_margin": 2.0, "mechanical_simplicity": 9.5, "mass_and_volume": 9.0, "fov_compatibility": 9.5},
                "Simple and no hinges, but fails EPS-001 >=15% OAP margin (~3.4 W vs 5.5 W load).",
            ),
            TradeOption(
                "EPS-OPT-B",
                "Body + Dual 3U Hinged Deployable Wings",
                {"power_margin": 9.0, "mechanical_simplicity": 7.0, "mass_and_volume": 7.5, "fov_compatibility": 8.5},
                "Closes EPS-001 with >100% conceptual OAP cushion (~11.2 W) while clearing nadir 30 deg FOV.",
            ),
            TradeOption(
                "EPS-OPT-C",
                "4-Wing Gimballed Deployables",
                {"power_margin": 10.0, "mechanical_simplicity": 3.5, "mass_and_volume": 4.5, "fov_compatibility": 5.0},
                "Excessive deployment/gimbal risk and potential optical FOV interference for 3U scope.",
            ),
        ],
    )

    adcs_trade = evaluate_trade_study(
        trade_id="TRD-ADCS-01",
        title="ADCS Sensor and Actuator Suite",
        criteria=[
            TradeCriterion("pointing_compliance", 0.35),
            TradeCriterion("mass_power_volume", 0.30),
            TradeCriterion("detumble_reliability", 0.20),
            TradeCriterion("integration_complexity", 0.15),
        ],
        options=[
            TradeOption(
                "ADCS-OPT-A",
                "Magnetorquers + Sun/Mag Sensors Only",
                {"pointing_compliance": 3.0, "mass_power_volume": 9.5, "detumble_reliability": 8.5, "integration_complexity": 9.0},
                "Cannot reliably achieve +/-2.0 deg 3-axis nadir pointing (ADCS-002).",
            ),
            TradeOption(
                "ADCS-OPT-B",
                "3-Axis Reaction Wheels + Magnetorquers + Sun/Mag/IMU/Nadir",
                {"pointing_compliance": 8.5, "mass_power_volume": 7.5, "detumble_reliability": 9.0, "integration_complexity": 7.5},
                "Meets +/-2.0 deg nadir pointing and +/-0.5 deg sunlit knowledge within 0.48 kg / 0.45 U.",
            ),
            TradeOption(
                "ADCS-OPT-C",
                "3-Axis RW/MTQ + Miniature Star Tracker",
                {"pointing_compliance": 10.0, "mass_power_volume": 4.5, "detumble_reliability": 8.5, "integration_complexity": 4.5},
                "Over-specified accuracy with star-tracker baffle volume and stray-light constraints.",
            ),
        ],
    )

    com_trade = evaluate_trade_study(
        trade_id="TRD-COM-01",
        title="Communications and Downlink Architecture",
        criteria=[
            TradeCriterion("data_volume_closure", 0.35),
            TradeCriterion("link_robustness", 0.25),
            TradeCriterion("power_and_mass", 0.20),
            TradeCriterion("antenna_packaging", 0.20),
        ],
        options=[
            TradeOption(
                "COM-OPT-A",
                "UHF-Only (9.6 kbps TT&C + Payload)",
                {"data_volume_closure": 3.0, "link_robustness": 9.0, "power_and_mass": 9.0, "antenna_packaging": 8.0},
                "Only ~1.4 MB/day capacity at 9.6 kbps over 20 min contact; bottlenecks radiometer data.",
            ),
            TradeOption(
                "COM-OPT-B",
                "Dual-Band UHF TT&C (9.6 kbps) + S-Band Downlink (1.0 Mbps)",
                {"data_volume_closure": 9.0, "link_robustness": 9.0, "power_and_mass": 7.5, "antenna_packaging": 8.0},
                "Combines omnidirectional UHF recovery with ~150 MB/day S-band downlink at >6 dB margin.",
            ),
            TradeOption(
                "COM-OPT-C",
                "UHF TT&C + X-Band High-Rate Downlink",
                {"data_volume_closure": 10.0, "link_robustness": 6.5, "power_and_mass": 4.0, "antenna_packaging": 5.5},
                "Excessive DC power, thermal load, and narrow-beam pointing penalty for 3U baseline.",
            ),
        ],
    )

    str_thm_trade = evaluate_trade_study(
        trade_id="TRD-STR-01",
        title="Primary Structure and Thermal Control Concept",
        criteria=[
            TradeCriterion("accessibility_integration", 0.30),
            TradeCriterion("structural_stiffness_mass", 0.30),
            TradeCriterion("thermal_compliance", 0.25),
            TradeCriterion("cost_simplicity", 0.15),
        ],
        options=[
            TradeOption(
                "STR-OPT-A",
                "Modular Al 7075 Frame + Passive Thermal + Battery Survival Heater",
                {"accessibility_integration": 9.0, "structural_stiffness_mass": 8.5, "thermal_compliance": 9.0, "cost_simplicity": 8.0},
                "Supports modular stack assembly, GSE port access (INT-002), >=90 Hz stiffness, and 0 degC battery floor.",
            ),
            TradeOption(
                "STR-OPT-B",
                "Monocoque Chassis + Pure Passive Thermal (No Heater)",
                {"accessibility_integration": 5.0, "structural_stiffness_mass": 8.5, "thermal_compliance": 4.5, "cost_simplicity": 8.5},
                "Tight internal access during integration and high cold-case risk for THM-002 Li-ion charging.",
            ),
            TradeOption(
                "STR-OPT-C",
                "CFRP Composite Frame + Active Heat Pipes/Louvers",
                {"accessibility_integration": 6.0, "structural_stiffness_mass": 7.5, "thermal_compliance": 9.5, "cost_simplicity": 3.0},
                "Unjustified mechanical/thermal complexity and outgassing qualification burden for 3U demo.",
            ),
        ],
    )

    combined_df = pd.concat(
        [eps_trade, adcs_trade, com_trade, str_thm_trade],
        ignore_index=True,
    )

    return {
        "eps_models": eps_models,
        "rf_models": rf_models,
        "trade_tables": {
            "TRD-EPS-01": eps_trade,
            "TRD-ADCS-01": adcs_trade,
            "TRD-COM-01": com_trade,
            "TRD-STR-01": str_thm_trade,
        },
        "combined_scores_df": combined_df,
    }


def export_trade_study_reports(
    csv_path: Path | str = "analysis/trade_study_scores.csv",
    md_path: Path | str = "analysis/trade_studies_summary.md",
) -> None:
    """Run all trade studies and export CSV scores plus Markdown analysis report."""
    results = run_all_phase2_trade_studies()
    combined_df: pd.DataFrame = results["combined_scores_df"]  # type: ignore[assignment]
    eps_models: List[OrbitalPowerResult] = results["eps_models"]  # type: ignore[assignment]
    rf_models: List[RfLinkResult] = results["rf_models"]  # type: ignore[assignment]
    trade_tables: Dict[str, pd.DataFrame] = results["trade_tables"]  # type: ignore[assignment]

    csv_out = Path(csv_path)
    csv_out.parent.mkdir(parents=True, exist_ok=True)
    summary_cols = ["trade_id", "trade_title", "rank", "selected", "option_id", "option_name", "weighted_score", "rationale"]
    combined_df[summary_cols].to_csv(csv_out, index=False)

    lines: List[str] = [
        "# Phase 2 Trade-Off Studies Summary — ATMOS-3U",
        "",
        "Generated programmatically by [trade_studies.py](../src/trade_studies.py). "
        "All numerical performance estimates below use **explicit conceptual analytical assumptions** "
        "evaluated at the 500 km SSO baseline (`0.38` worst-case eclipse fraction).",
        "",
        "## 1. Analytical Pre-Screening Models",
        "",
        "### 1.1 Orbital Power Balance Screening (`EPS-001`)",
        "",
        "| Solar Array Option | Effective Area (m^2) | Sunlit Raw (W) | Orbit Avg Power (W) | Assumed Load (W) | Margin (%) | Meets >=15% (`EPS-001`) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for m in eps_models:
        lines.append(
            f"| {m.option_name} | {m.effective_area_m2:.4f} | {m.sunlit_power_w:.2f} | "
            f"{m.orbit_average_power_w:.2f} | {m.assumed_oap_load_w:.2f} | {m.generation_margin_pct:+.1f}% | "
            f"{'PASS' if m.meets_eps_001_margin else 'FAIL'} |"
        )

    lines.extend(
        [
            "",
            "### 1.2 Conceptual RF Link & Daily Capacity Screening (`COM-001`, `COM-002`)",
            "",
            "| Band & Rate | Slant Range @ 10 deg (km) | FSPL (dB) | Conceptual Eb/N0 (dB) | Required Eb/N0 (dB) | Link Margin (dB) | Daily Cap @ 20 min (MB) | Meets >=6 dB |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
        ]
    )
    for r in rf_models:
        lines.append(
            f"| {r.band_name} | {r.slant_range_km:.1f} | {r.fspl_db:.2f} | "
            f"{r.eb_n0_db:.2f} | {r.required_eb_n0_db:.1f} | {r.link_margin_db:+.2f} | "
            f"{r.daily_capacity_mb:.2f} | {'PASS' if r.meets_6db_margin else 'FAIL'} |"
        )

    lines.extend(["", "## 2. Weighted Decision Matrices"])
    for trade_id, df in trade_tables.items():
        title = df.iloc[0]["trade_title"]
        lines.extend(
            [
                "",
                f"### {trade_id}: {title}",
                "",
                "| Rank | Selected | Option ID | Candidate Architecture | Weighted Score (/10) | Rationale |",
                "| :---: | :---: | :--- | :--- | ---: | :--- |",
            ]
        )
        for _, row in df.iterrows():
            sel_mark = "YES" if bool(row["selected"]) else "no"
            lines.append(
                f"| {int(row['rank'])} | {sel_mark} | {row['option_id']} | {row['option_name']} | "
                f"{row['weighted_score']:.3f} | {row['rationale']} |"
            )

    lines.append("")
    md_out = Path(md_path)
    md_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    """CLI entry point to run and export Phase 2 trade studies."""
    parser = argparse.ArgumentParser(description="Run ATMOS-3U Phase 2 trade-off studies.")
    parser.add_argument("--csv-out", default="analysis/trade_study_scores.csv")
    parser.add_argument("--md-out", default="analysis/trade_studies_summary.md")
    args = parser.parse_args()

    export_trade_study_reports(csv_path=args.csv_out, md_path=args.md_out)
    print(f"Exported trade study scores to {args.csv_out} and summary to {args.md_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
