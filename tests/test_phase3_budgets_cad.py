"""Automated Pytest verification suite for Phase 3 CAD packaging, budgets, and structural sizing."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.budgets import (
    compute_mass_cg_moi_budget,
    compute_power_energy_budget,
    compute_rf_data_budget,
    compute_thermal_budget,
    export_all_budgets,
)
from src.structural_analysis import compute_structural_sizing, export_structural_report


def test_cad_geometry_verification_artifacts_exist_and_pass() -> None:
    """FreeCAD 3U assembly artifacts and geometric clearance checks must pass."""
    cad_dir = REPO_ROOT / "cad"
    assert (cad_dir / "atmos3u_3u_assembly.FCStd").exists()
    assert (cad_dir / "atmos3u_3u_assembly.step").exists()

    ver_path = cad_dir / "cad_geometry_verification.json"
    assert ver_path.exists()
    ver = json.loads(ver_path.read_text(encoding="utf-8"))

    assert ver["rails_envelope_mm"]["cds_compliant_100x100x340_5"] is True
    assert ver["protrusion_within_6_5mm_cds"] is True
    assert ver["stowed_max_protrusion_mm"] <= 6.5
    assert ver["clearance_meets_int_001_2mm"] is True
    assert ver["min_internal_clearance_to_deployer_wall_mm"] >= 2.0
    assert ver["nadir_fov_unobstructed_pay_003"] is True
    assert ver["nadir_fov_cone_intersection_mm3"] == 0.0


def test_mass_cg_moi_budget_meets_sys_002_and_str_002() -> None:
    """Mass, CG offset, and MOI calculations must satisfy Phase 1 mass and CG bounds."""
    df, summary = compute_mass_cg_moi_budget(
        REPO_ROOT / "data" / "components" / "conceptual_components.csv"
    )
    assert len(df) == 13
    assert summary["total_mass_kg"] <= 4.00
    assert summary["mass_with_10pct_margin_kg"] <= 6.00
    assert summary["meets_str_002_cg_bounds"] is True
    assert summary["moi_kg_m2"]["Ixx"] > summary["moi_kg_m2"]["Izz"]


def test_power_thermal_and_rf_budgets_close() -> None:
    """Power, transient thermal balance, and RF/data budgets must satisfy Phase 1 requirements."""
    _, power = compute_power_energy_budget()
    assert power["meets_eps_001_15pct_margin"] is True
    assert power["meets_eps_002_nominal_dod_30pct"] is True
    assert power["meets_eps_002_peak_dod_50pct"] is True

    therm_df, thermal = compute_thermal_budget()
    assert len(therm_df) == 3
    assert thermal["all_nodes_within_limits"] is True
    assert thermal["meets_thm_003_1c_per_min"] is True

    _, rf = compute_rf_data_budget()
    assert rf["meets_com_001_002_and_obc_002"] is True


def test_structural_sizing_meets_str_003_and_str_004(tmp_path: Path) -> None:
    """Preliminary structural stiffness and Miles 3-sigma MoS checks must pass."""
    res = compute_structural_sizing()
    assert res.meets_str_003_90hz is True
    assert res.meets_str_004_mos is True
    assert res.mos_yield >= 0.25
    assert res.mos_ultimate >= 0.35

    rep = tmp_path / "structural.md"
    export_structural_report(rep)
    assert rep.exists()

    summaries = export_all_budgets(
        budgets_dir=tmp_path / "budgets",
        report_path=tmp_path / "budgets.md",
    )
    assert (tmp_path / "budgets" / "mass_cg_moi_budget.csv").exists()
    assert (tmp_path / "budgets" / "thermal_budget.csv").exists()
    assert summaries["thermal"]["all_nodes_within_limits"] is True
