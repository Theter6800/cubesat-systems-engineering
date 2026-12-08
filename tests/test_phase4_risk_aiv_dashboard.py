"""Automated Pytest verification suite for Phase 4 risks, FMEA, VCD/AIV, and dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard.app import (
    load_portfolio_data,
    make_cad_stack_diagram,
    make_fmea_rpn_chart,
    make_mass_breakdown_chart,
    make_requirements_chart,
    make_risk_comparison_chart,
    make_thermal_envelope_chart,
    make_trade_study_chart,
)
from src.risk_and_verification import (
    export_verification_and_aiv_reports,
    validate_risks_and_fmea,
)


def test_fmea_and_risk_register_validate_cleanly() -> None:
    """All FMEA RPN math, component IDs, risk scores, and requirement links must be valid."""
    report = validate_risks_and_fmea(
        requirements_csv=REPO_ROOT / "data" / "requirements" / "system_requirements.csv",
        components_csv=REPO_ROOT / "data" / "components" / "conceptual_components.csv",
        fmea_csv=REPO_ROOT / "data" / "risks" / "fmea_register.csv",
        risk_csv=REPO_ROOT / "data" / "risks" / "risk_register.csv",
    )
    assert report.is_valid, f"Risk/FMEA errors: {report.errors}"
    assert report.fmea_count == 12
    assert report.risk_count == 10
    assert report.vcd_count == 38
    assert report.high_risk_post_count == 0


def test_verification_control_matrix_and_aiv_exports(tmp_path: Path) -> None:
    """VCD must cover all 38 requirements without fabricating physical test completions."""
    vcd_csv = tmp_path / "vcd.csv"
    vcd_md = tmp_path / "vcd.md"
    aiv_md = tmp_path / "aiv.md"

    vcd_df = export_verification_and_aiv_reports(
        requirements_csv=REPO_ROOT / "data" / "requirements" / "system_requirements.csv",
        vcd_csv_out=vcd_csv,
        vcd_md_out=vcd_md,
        aiv_md_out=aiv_md,
    )
    assert len(vcd_df) == 38
    assert vcd_csv.exists()
    assert vcd_md.exists()
    assert aiv_md.exists()

    # Physical test requirements must remain marked Planned rather than fabricated passed
    test_rows = vcd_df[vcd_df["verification_method"] == "Test"]
    assert all("Planned" in status or "Automated Script" in status for status in test_rows["conceptual_status"])


def test_dashboard_data_loaders_and_plotly_figures() -> None:
    """Dashboard data loader and every Plotly figure builder must succeed cleanly."""
    data = load_portfolio_data(REPO_ROOT)
    assert len(data["requirements"]) == 38
    assert len(data["vcd"]) == 38
    assert len(data["risks"]) == 10
    assert len(data["fmea"]) == 12

    figs = [
        make_requirements_chart(data["requirements"]),
        make_trade_study_chart(data["trade_scores"]),
        make_mass_breakdown_chart(data["mass_budget"]),
        make_cad_stack_diagram(data["cad_ver"], data["budget_summary"]["mass_cg_moi"]["cg_mm"]["z"]),
        make_thermal_envelope_chart(data["thermal_budget"]),
        make_risk_comparison_chart(data["risks"]),
        make_fmea_rpn_chart(data["fmea"]),
    ]
    assert all(isinstance(fig, go.Figure) and len(fig.data) > 0 for fig in figs)
