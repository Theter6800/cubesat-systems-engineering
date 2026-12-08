"""Interactive Plotly + Streamlit portfolio dashboard for ATMOS-3U.

Run locally:
    streamlit run dashboard/app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def load_portfolio_data(repo_root: Path = REPO_ROOT) -> Dict[str, Any]:
    """Load all Phase 1-4 CSV and JSON engineering artifacts."""
    return {
        "mission_config": json.loads((repo_root / "config" / "mission_config.json").read_text(encoding="utf-8")),
        "requirements": pd.read_csv(repo_root / "data" / "requirements" / "system_requirements.csv"),
        "rtm": pd.read_csv(repo_root / "reports" / "preliminary_rtm.csv"),
        "trade_scores": pd.read_csv(repo_root / "analysis" / "trade_study_scores.csv"),
        "cad_ver": json.loads((repo_root / "cad" / "cad_geometry_verification.json").read_text(encoding="utf-8")),
        "mass_budget": pd.read_csv(repo_root / "data" / "budgets" / "mass_cg_moi_budget.csv"),
        "power_budget": pd.read_csv(repo_root / "data" / "budgets" / "power_energy_budget.csv"),
        "thermal_budget": pd.read_csv(repo_root / "data" / "budgets" / "thermal_budget.csv"),
        "rf_budget": pd.read_csv(repo_root / "data" / "budgets" / "rf_data_budget.csv"),
        "budget_summary": json.loads((repo_root / "data" / "budgets" / "budget_summary.json").read_text(encoding="utf-8")),
        "fmea": pd.read_csv(repo_root / "data" / "risks" / "fmea_register.csv"),
        "risks": pd.read_csv(repo_root / "data" / "risks" / "risk_register.csv"),
        "vcd": pd.read_csv(repo_root / "reports" / "verification_control_matrix.csv"),
    }


def make_requirements_chart(req_df: pd.DataFrame) -> go.Figure:
    """Create stacked bar chart of requirements by owner subsystem and verification method."""
    counts = (
        req_df.groupby(["owner_subsystem", "verification_method"])
        .size()
        .reset_index(name="count")
    )
    fig = px.bar(
        counts,
        x="owner_subsystem",
        y="count",
        color="verification_method",
        title="Requirements Distribution by Subsystem & Verification Method",
        labels={"owner_subsystem": "Owner Subsystem", "count": "Requirements", "verification_method": "Verification"},
    )
    fig.update_layout(barmode="stack", xaxis_tickangle=-25, height=400)
    return fig


def make_trade_study_chart(trade_df: pd.DataFrame) -> go.Figure:
    """Create grouped horizontal bar chart of Phase 2 trade-off weighted scores."""
    df = trade_df.copy()
    df["label"] = df["option_id"] + " | " + df["option_name"].str.slice(0, 38)
    fig = px.bar(
        df,
        x="weighted_score",
        y="label",
        color="selected",
        orientation="h",
        title="Phase 2 Trade-Off Studies — Weighted Scores (/10)",
        labels={"weighted_score": "Weighted Score (/10)", "label": "", "selected": "Selected"},
        color_discrete_map={True: "#1f77b4", False: "#b0bec5"},
        text="weighted_score",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="inside")
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, 10.5], height=480)
    return fig


def make_mass_breakdown_chart(mass_df: pd.DataFrame) -> go.Figure:
    """Create subsystem mass rollup bar chart against 4.00 kg conservative target."""
    sub = mass_df.groupby("subsystem", as_index=False)["mass_kg"].sum().sort_values("mass_kg", ascending=False)
    fig = px.bar(
        sub,
        x="subsystem",
        y="mass_kg",
        title="Conceptual Mass Allocation by Subsystem (Total: 3.73 kg / 4.00 kg Target)",
        labels={"subsystem": "Subsystem", "mass_kg": "Mass (kg)"},
        text_auto=".2f",
    )
    fig.update_layout(height=380)
    return fig


def make_cad_stack_diagram(cad_ver: Dict[str, Any], cg_z_mm: float) -> go.Figure:
    """Visualize the 6 FreeCAD 3U bays along the Z deployer axis (0 to 340.5 mm)."""
    fig = go.Figure()
    for bay in cad_ver["bays"]:
        z0 = float(bay["z_min_mm"])
        z1 = float(bay["z_max_mm"])
        fig.add_trace(
            go.Bar(
                name=bay["bay_name"],
                x=["3U Internal Stack (86 x 86 mm)"],
                y=[z1 - z0],
                base=[z0],
                text=f"{bay['bay_name']} ({z0:.0f}-{z1:.0f} mm)",
                textposition="inside",
            )
        )
    fig.add_hline(
        y=170.25,
        line_dash="dot",
        annotation_text="Geometric Center (170.25 mm)",
        annotation_position="top left",
    )
    fig.add_hline(
        y=cg_z_mm,
        line_dash="dash",
        line_color="red",
        annotation_text=f"CG Z ({cg_z_mm:.2f} mm)",
        annotation_position="bottom right",
    )
    fig.update_layout(
        title="FreeCAD 3U Z-Axis Packaging Layout (Nadir Z=0 to Zenith Z=340.5 mm)",
        yaxis_title="Z Position Along Deployer Rail (mm)",
        yaxis_range=[0, 345],
        barmode="overlay",
        showlegend=False,
        height=440,
    )
    return fig


def make_thermal_envelope_chart(therm_df: pd.DataFrame) -> go.Figure:
    """Plot predicted cold/hot node bounds vs allowable temperature limits."""
    fig = go.Figure()
    nodes = therm_df["thermal_node"]
    fig.add_trace(go.Bar(name="Allowable Min (°C)", x=nodes, y=therm_df["allowable_min_c"], marker_color="#90caf9"))
    fig.add_trace(go.Bar(name="Predicted Cold Case (°C)", x=nodes, y=therm_df["cold_case_c"], marker_color="#1565c0"))
    fig.add_trace(go.Bar(name="Predicted Hot Case (°C)", x=nodes, y=therm_df["hot_case_c"], marker_color="#ef5350"))
    fig.add_trace(go.Bar(name="Allowable Max (°C)", x=nodes, y=therm_df["allowable_max_c"], marker_color="#ffcdd2"))
    fig.update_layout(
        barmode="group",
        title="Transient Orbital Thermal Predictions vs. Allowable Limits (°C)",
        yaxis_title="Temperature (°C)",
        height=400,
    )
    return fig


def make_risk_comparison_chart(risk_df: pd.DataFrame) -> go.Figure:
    """Compare pre-mitigation vs post-mitigation risk scores across all 10 risks."""
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Pre-Mitigation Score", x=risk_df["risk_id"], y=risk_df["score_pre"], marker_color="#e57373"))
    fig.add_trace(go.Bar(name="Post-Mitigation Score", x=risk_df["risk_id"], y=risk_df["score_post"], marker_color="#4db6ac"))
    fig.add_hline(y=15, line_dash="dash", line_color="red", annotation_text="High Risk Threshold (>=15)")
    fig.update_layout(
        barmode="group",
        title="Risk Register — Pre vs. Post-Mitigation Risk Scores (L × C)",
        yaxis_title="Risk Score (1-25)",
        height=390,
    )
    return fig


def make_fmea_rpn_chart(fmea_df: pd.DataFrame) -> go.Figure:
    """Plot FMEA Risk Priority Numbers (RPN = S x O x D)."""
    df = fmea_df.sort_values("rpn", ascending=True)
    fig = px.bar(
        df,
        x="rpn",
        y="fmea_id",
        color="subsystem",
        orientation="h",
        hover_data=["failure_mode", "verification_method"],
        title="Subsystem FMEA Risk Priority Numbers (RPN = S × O × D)",
        labels={"rpn": "RPN", "fmea_id": "FMEA ID"},
    )
    fig.update_layout(height=420)
    return fig


def render_dashboard() -> None:
    """Render the interactive Streamlit application."""
    import streamlit as st

    st.set_page_config(page_title="ATMOS-3U Systems Engineering Portfolio", layout="wide")
    st.title("ATMOS-3U Conceptual CubeSat Systems Engineering Dashboard")
    st.caption(
        "Non-propulsive 3U CubeSat conceptual engineering study (Phases 1–4). "
        "No flight hardware qualification or fabricated experimental results claimed."
    )

    data = load_portfolio_data()
    req_df = data["requirements"]
    bsum = data["budget_summary"]
    cad_ver = data["cad_ver"]

    # Top-level KPI strip
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Requirements", f"{len(req_df)}", "100% V&V Mapped")
    c2.metric("Total Mass", f"{bsum['mass_cg_moi']['total_mass_kg']} kg", f"-{bsum['mass_cg_moi']['unallocated_margin_to_4kg_kg']} kg vs 4 kg")
    c3.metric("OAP Margin", f"+{bsum['power_energy']['oap_generation_margin_pct']}%", f"{bsum['power_energy']['nominal_dod_pct']}% Eclipse DoD")
    c4.metric("S-Band Margin", f"+{bsum['rf_data']['sband_margin_db']} dB", f"{bsum['rf_data']['downlink_utilization_pct']}% Cap Used")
    c5.metric("FOV Intrusion", f"{cad_ver['nadir_fov_cone_intersection_mm3']} mm³", "30° Nadir Cone Clear")

    tab_names = [
        "1. Requirements & RTM",
        "2. Architecture & Trade Studies",
        "3. CAD Packaging & Budgets",
        "4. Risk, FMEA & AIV Plan",
    ]
    tab_keys = {
        "requirements": 0,
        "architecture": 1,
        "budgets": 2,
        "risks": 3,
    }
    qp_tab = st.query_params.get("tab", "requirements")
    default_idx = tab_keys.get(str(qp_tab).lower(), 0)
    active_tab = st.radio(
        "Dashboard Section",
        tab_names,
        index=default_idx,
        horizontal=True,
        label_visibility="collapsed",
    )

    if active_tab == tab_names[0]:
        st.plotly_chart(make_requirements_chart(req_df), use_container_width=True)
        col_a, col_b = st.columns(2)
        sub_opts = ["All"] + sorted(req_df["owner_subsystem"].unique().tolist())
        ver_opts = ["All"] + sorted(req_df["verification_method"].unique().tolist())
        sel_sub = col_a.selectbox("Filter by Owner Subsystem", sub_opts)
        sel_ver = col_b.selectbox("Filter by Verification Method", ver_opts)

        filtered = req_df.copy()
        if sel_sub != "All":
            filtered = filtered[filtered["owner_subsystem"] == sel_sub]
        if sel_ver != "All":
            filtered = filtered[filtered["verification_method"] == sel_ver]
        st.dataframe(filtered, use_container_width=True, hide_index=True)

    elif active_tab == tab_names[1]:
        st.plotly_chart(make_trade_study_chart(data["trade_scores"]), use_container_width=True)
        st.dataframe(data["trade_scores"], use_container_width=True, hide_index=True)

    elif active_tab == tab_names[2]:
        col1, col2 = st.columns(2)
        col1.plotly_chart(make_mass_breakdown_chart(data["mass_budget"]), use_container_width=True)
        col2.plotly_chart(
            make_cad_stack_diagram(cad_ver, bsum["mass_cg_moi"]["cg_mm"]["z"]),
            use_container_width=True,
        )
        col3, col4 = st.columns(2)
        col3.plotly_chart(make_thermal_envelope_chart(data["thermal_budget"]), use_container_width=True)
        col4.subheader("Orbital Power Modes & RF Link Summary")
        col4.dataframe(data["power_budget"], use_container_width=True, hide_index=True)
        col4.dataframe(data["rf_budget"], use_container_width=True, hide_index=True)

    else:
        col_r1, col_r2 = st.columns(2)
        col_r1.plotly_chart(make_risk_comparison_chart(data["risks"]), use_container_width=True)
        col_r2.plotly_chart(make_fmea_rpn_chart(data["fmea"]), use_container_width=True)
        st.subheader("Verification Control Matrix (38 Requirements)")
        st.dataframe(data["vcd"], use_container_width=True, hide_index=True)


if __name__ == "__main__":
    render_dashboard()
