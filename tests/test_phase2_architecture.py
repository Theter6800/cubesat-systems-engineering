"""Automated Pytest verification suite for Phase 2 functional architecture and trade studies."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.architecture_validator import validate_phase2_artifacts
from src.trade_studies import (
    TradeCriterion,
    TradeOption,
    compute_orbital_power_balance,
    compute_rf_link_and_volume,
    evaluate_trade_study,
    export_trade_study_reports,
    run_all_phase2_trade_studies,
)


def test_phase2_cross_artifact_validation_passes() -> None:
    """Functional decomposition, components, and interfaces must validate cleanly against Phase 1."""
    report = validate_phase2_artifacts(
        requirements_csv=REPO_ROOT / "data" / "requirements" / "system_requirements.csv",
        functions_csv=REPO_ROOT / "architecture" / "functional_decomposition.csv",
        components_csv=REPO_ROOT / "data" / "components" / "conceptual_components.csv",
        n2_csv=REPO_ROOT / "data" / "interfaces" / "n2_interface_matrix.csv",
        interfaces_csv=REPO_ROOT / "data" / "interfaces" / "interface_control_register.csv",
    )
    assert report.is_valid, f"Phase 2 validation errors: {report.to_dict()}"
    assert report.function_count == 28
    assert report.component_count == 13
    assert report.interface_count == 18
    assert report.total_mass_kg <= 4.00
    assert report.total_volume_u <= 3.00
    assert report.payload_mass_kg <= 0.80
    assert report.payload_volume_u <= 1.00


def test_orbital_power_balance_screening() -> None:
    """Body-only array fails EPS-001 15% margin while dual deployable wings close cleanly."""
    body_only = compute_orbital_power_balance("Body Only", effective_area_m2=0.028)
    dual_wings = compute_orbital_power_balance("Dual Wings", effective_area_m2=0.092)

    assert not body_only.meets_eps_001_margin
    assert dual_wings.meets_eps_001_margin
    assert dual_wings.orbit_average_power_w > body_only.orbit_average_power_w


def test_rf_link_budget_and_capacity_screening() -> None:
    """UHF TT&C and S-band payload links must clear >= 6 dB conceptual margin at 10 deg elevation."""
    uhf = compute_rf_link_and_volume(
        band_name="UHF",
        frequency_mhz=437.0,
        tx_power_dbw=0.0,
        tx_antenna_gain_dbi=0.0,
        rx_antenna_gain_dbi=14.0,
        system_noise_temp_k=500.0,
        data_rate_bps=9_600.0,
    )
    sband = compute_rf_link_and_volume(
        band_name="S-Band",
        frequency_mhz=2250.0,
        tx_power_dbw=3.0,
        tx_antenna_gain_dbi=6.0,
        rx_antenna_gain_dbi=34.0,
        system_noise_temp_k=400.0,
        data_rate_bps=1_000_000.0,
    )
    assert uhf.meets_6db_margin
    assert sband.meets_6db_margin
    assert sband.daily_capacity_mb > 100.0 * uhf.daily_capacity_mb


def test_trade_study_weight_and_score_validation() -> None:
    """Trade study evaluator must enforce weight normalization and score bounds."""
    with pytest.raises(ValueError, match="sum to 1.0"):
        evaluate_trade_study(
            "BAD",
            "Bad Weights",
            [TradeCriterion("c1", 0.5), TradeCriterion("c2", 0.3)],
            [TradeOption("O1", "Opt 1", {"c1": 5.0, "c2": 5.0}, "test")],
        )

    with pytest.raises(ValueError, match="bounds"):
        evaluate_trade_study(
            "BAD",
            "Out of range score",
            [TradeCriterion("c1", 1.0)],
            [TradeOption("O1", "Opt 1", {"c1": 11.0}, "test")],
        )


def test_all_phase2_trade_studies_and_exports(tmp_path: Path) -> None:
    """Verify selected options across all four Phase 2 trade studies and report export."""
    results = run_all_phase2_trade_studies()
    tables = results["trade_tables"]

    assert tables["TRD-EPS-01"].iloc[0]["option_id"] == "EPS-OPT-B"
    assert tables["TRD-ADCS-01"].iloc[0]["option_id"] == "ADCS-OPT-B"
    assert tables["TRD-COM-01"].iloc[0]["option_id"] == "COM-OPT-B"
    assert tables["TRD-STR-01"].iloc[0]["option_id"] == "STR-OPT-A"

    csv_out = tmp_path / "scores.csv"
    md_out = tmp_path / "summary.md"
    export_trade_study_reports(csv_path=csv_out, md_path=md_out)
    assert csv_out.exists()
    assert md_out.exists()
    assert "TRD-EPS-01" in md_out.read_text(encoding="utf-8")
