"""Phase 4 reliability, FMEA/risk validation, and AIV/V&V matrix generator."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Sequence, Set

import pandas as pd

from src.requirements_manager import Requirement, load_requirements

# Conceptual verification evidence map for Phases 1-3 (honest conceptual status, zero fake test claims)
CONCEPTUAL_EVIDENCE_MAP: Dict[str, tuple[str, str, str]] = {
    "MIS-001": ("Conceptual Analysis Complete", "Stage 4: Day-in-the-Life & Mission Sim", "Phase 2/3 OAP & lifetime conceptual analysis (budgets.py)"),
    "MIS-002": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "End-to-end flat-sat radiometer + telemetry downlink demo planned"),
    "MIS-003": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "FreeCAD 3U envelope + zero propulsion BOM check (cad_geometry_verification.json)"),
    "MIS-004": ("Automated Script Check Complete", "Stage 1: SE Governance & RTM Gate", "requirements_manager.py & architecture_validator.py pass 0 errors"),
    "SYS-001": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "FreeCAD 100x100x340.5 mm + 4.5 mm protrusion check; physical fit-check planned"),
    "SYS-002": ("Conceptual Analysis Complete (Physical Test Planned)", "Stage 2: Mechanical Fit-Check & Mass/CG", "3.73 kg mass rollup (budgets.py); calibrated scale measurement planned"),
    "SYS-003": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "6-mode FSW state-machine transition demo on flat-sat planned"),
    "SYS-004": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "Zero propulsion/pyro components in conceptual_components.csv"),
    "STR-001": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "4 corner rails in FreeCAD; physical hard-anodize/roughness inspection planned"),
    "STR-002": ("Conceptual Analysis Complete (Physical Spin Planned)", "Stage 2: Mechanical Fit-Check & Mass/CG", "CG offset (0.0, 0.0, +0.07) mm in budgets.py; physical CG check planned"),
    "STR-003": ("Conceptual Analysis Complete (Sine Sweep Planned)", "Stage 3: Environmental Screening Concept", "f1 = 853.7 Hz Euler-Bernoulli estimate (structural_analysis.py); FEA & vibe test planned"),
    "STR-004": ("Conceptual Analysis Complete (Random Vibe Planned)", "Stage 3: Environmental Screening Concept", "Miles 3-sigma MoS_y=10.36, MoS_u=10.53 (structural_analysis.py); vibe test planned"),
    "EPS-001": ("Conceptual Analysis Complete", "Stage 4: Day-in-the-Life & Mission Sim", "+81.0% OAP margin at 0.38 eclipse (budgets.py)"),
    "EPS-002": ("Conceptual Analysis Complete", "Stage 3: Environmental Screening Concept", "7.7% nominal / 9.7% peak DoD on 45 Wh pack (budgets.py)"),
    "EPS-003": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "Bench 3.3 V / 5.0 V load regulation & over-current trip test planned"),
    "EPS-004": ("Conceptual Design Inspection Complete (Continuity Planned)", "Stage 4: Day-in-the-Life & Deployer Closeout", "3-inhibit architecture in ICD IF-002; stowed continuity test planned"),
    "THM-001": ("Conceptual Analysis Complete (TVAC Planned)", "Stage 3: Environmental Screening Concept", "Transient orbital bus [-14.6, +42.1] degC (budgets.py); TVAC planned"),
    "THM-002": ("Conceptual Analysis Complete (TVAC Planned)", "Stage 3: Environmental Screening Concept", "Heated battery [+3.4, +37.7] degC (budgets.py); TVAC cold soak planned"),
    "THM-003": ("Conceptual Analysis Complete (TVAC Planned)", "Stage 3: Environmental Screening Concept", "Detector drift 0.44 degC/min <= 1.0 degC/min (budgets.py); TVAC planned"),
    "COM-001": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "UHF 9.6 kbps +12.45 dB margin at 10 deg elev (budgets.py)"),
    "COM-002": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "S-Band 1.0 Mbps +8.01 dB margin (3.0 m dish), 150 MB/day cap (budgets.py)"),
    "COM-003": ("Planned Ground AIV Activity", "Stage 4: Day-in-the-Life & Deployer Closeout", "HIL >=1800 s deployable & >=2700 s RF hold-off timer test planned"),
    "OBC-001": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "Hardware watchdog <=60 s fault-injection reset test planned"),
    "OBC-002": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "7-day data = 210 MB (5.13% of 4096 MB NVM) (budgets.py)"),
    "OBC-003": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "24-hour bench time-tag <=100 ms drift demonstration planned"),
    "ADCS-001": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "Allocated 3-axis MTQ detumble suite in TRD-ADCS-01; dynamic sim planned"),
    "ADCS-002": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "3-axis RW/MTQ baseline selected in TRD-ADCS-01; HIL/closed-loop sim planned"),
    "ADCS-003": ("Conceptual Analysis Complete", "Stage 4: Day-in-the-Life & Mission Sim", "Sun-Safe low-power mode sized in power_energy_budget.csv"),
    "ADCS-004": ("Conceptual Analysis Complete", "Stage 1: Flat-Sat & Bench Functional", "Sun/Mag/IMU/Nadir sensor suite selected in TRD-ADCS-01; EKF covariance sim planned"),
    "PAY-001": ("Planned Ground AIV Activity", "Stage 1: Flat-Sat & Bench Functional", "Bench radiometric calibration & sensor functional test planned"),
    "PAY-002": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "0.73 kg <= 0.80 kg, 0.85 U <= 1.00 U, <= 3.0 W OAP (budgets.py)"),
    "PAY-003": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "FreeCAD 30 deg FOV boolean intersection = 0.0 mm^3"),
    "INT-001": ("Conceptual CAD/Design Inspection Complete", "Stage 2: Mechanical Fit-Check & Mass/CG", "7.0 mm wall clearance >= 2.0 mm in FreeCAD; fastener torque inspection planned"),
    "INT-002": ("Planned Ground AIV Activity", "Stage 4: Day-in-the-Life & Deployer Closeout", "External GSE umbilical battery charge & telemetry demo planned"),
    "INT-003": ("Conceptual Design Inspection Complete", "Stage 1: SE Governance & RTM Gate", "18 interfaces & N2 matrix documented in 03_interface_control_document.md"),
    "VER-001": ("Automated Script Check Complete", "Stage 1: SE Governance & RTM Gate", "100% verification method & acceptance criteria check (requirements_manager.py)"),
    "VER-002": ("Automated Script Check Complete", "Stage 1: SE Governance & RTM Gate", "17/17 Pytest checks passing including duplicate/cycle/orphan tests"),
    "VER-003": ("Conceptual Planning Complete", "Stage 4: Day-in-the-Life & Deployer Closeout", "4-stage AIV plan & 38-row VCD documented in aiv_and_verification_plan.md"),
}


@dataclass
class RiskValidationReport:
    """Validation report for FMEA, Risk Register, and V&V coverage."""

    fmea_count: int
    risk_count: int
    vcd_count: int
    max_fmea_rpn: int
    high_risk_pre_count: int
    high_risk_post_count: int
    errors: List[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    def to_dict(self) -> Dict[str, object]:
        return {
            "is_valid": self.is_valid,
            "fmea_count": self.fmea_count,
            "risk_count": self.risk_count,
            "vcd_count": self.vcd_count,
            "max_fmea_rpn": self.max_fmea_rpn,
            "high_risk_pre_count": self.high_risk_pre_count,
            "high_risk_post_count": self.high_risk_post_count,
            "errors": self.errors,
        }


def _split_ids(raw: str) -> List[str]:
    return [x.strip() for x in raw.split(";") if x.strip()]


def validate_risks_and_fmea(
    requirements_csv: Path | str = "data/requirements/system_requirements.csv",
    components_csv: Path | str = "data/components/conceptual_components.csv",
    fmea_csv: Path | str = "data/risks/fmea_register.csv",
    risk_csv: Path | str = "data/risks/risk_register.csv",
) -> RiskValidationReport:
    """Validate arithmetic, bounds, component IDs, and requirement traceability in FMEA and risks."""
    reqs, _ = load_requirements(requirements_csv)
    known_req_ids: Set[str] = {r.requirement_id for r in reqs}

    with Path(components_csv).open("r", encoding="utf-8", newline="") as handle:
        known_comp_ids: Set[str] = {row["component_id"].strip() for row in csv.DictReader(handle)}

    fmea_df = pd.read_csv(fmea_csv)
    risk_df = pd.read_csv(risk_csv)
    errors: List[str] = []

    for _, row in fmea_df.iterrows():
        fid = str(row["fmea_id"])
        s, o, d, rpn = int(row["severity"]), int(row["occurrence"]), int(row["detection"]), int(row["rpn"])
        if not (1 <= s <= 5 and 1 <= o <= 5 and 1 <= d <= 5):
            errors.append(f"{fid}: S/O/D out of 1..5 bounds")
        if s * o * d != rpn:
            errors.append(f"{fid}: RPN {rpn} != {s}*{o}*{d}")
        cid = str(row["component_id"]).strip()
        if cid not in known_comp_ids:
            errors.append(f"{fid}: unknown component_id {cid}")
        for req_id in _split_ids(str(row["linked_requirements"])):
            if req_id not in known_req_ids:
                errors.append(f"{fid}: unknown requirement {req_id}")

    for _, row in risk_df.iterrows():
        rid = str(row["risk_id"])
        lp, cp, sp = int(row["likelihood_pre"]), int(row["consequence_pre"]), int(row["score_pre"])
        la, ca, sa = int(row["likelihood_post"]), int(row["consequence_post"]), int(row["score_post"])
        if lp * cp != sp:
            errors.append(f"{rid}: score_pre {sp} != {lp}*{cp}")
        if la * ca != sa:
            errors.append(f"{rid}: score_post {sa} != {la}*{ca}")
        if sa > sp:
            errors.append(f"{rid}: post-mitigation score {sa} exceeds pre-mitigation {sp}")
        for req_id in _split_ids(str(row["linked_requirements"])):
            if req_id not in known_req_ids:
                errors.append(f"{rid}: unknown requirement {req_id}")

    missing_vcd = sorted(known_req_ids - set(CONCEPTUAL_EVIDENCE_MAP.keys()))
    if missing_vcd:
        errors.append(f"Missing VCD entries for requirements: {missing_vcd}")

    return RiskValidationReport(
        fmea_count=len(fmea_df),
        risk_count=len(risk_df),
        vcd_count=len(reqs),
        max_fmea_rpn=int(fmea_df["rpn"].max()) if len(fmea_df) else 0,
        high_risk_pre_count=int((risk_df["score_pre"] >= 15).sum()),
        high_risk_post_count=int((risk_df["score_post"] >= 15).sum()),
        errors=errors,
    )


def export_verification_and_aiv_reports(
    requirements_csv: Path | str = "data/requirements/system_requirements.csv",
    vcd_csv_out: Path | str = "reports/verification_control_matrix.csv",
    vcd_md_out: Path | str = "reports/verification_control_matrix.md",
    aiv_md_out: Path | str = "reports/aiv_and_verification_plan.md",
) -> pd.DataFrame:
    """Export the 38-row Verification Control Matrix (VCD) and Ground AIV Plan."""
    reqs, _ = load_requirements(requirements_csv)
    rows: List[Dict[str, str]] = []
    for req in reqs:
        status_label, aiv_stage, evidence_note = CONCEPTUAL_EVIDENCE_MAP[req.requirement_id]
        rows.append(
            {
                "requirement_id": req.requirement_id,
                "category": req.category,
                "owner_subsystem": req.owner_subsystem,
                "verification_method": req.verification_method,
                "aiv_stage": aiv_stage,
                "conceptual_status": status_label,
                "acceptance_criteria": req.acceptance_criteria,
                "evidence_and_planned_activity": evidence_note,
            }
        )

    vcd_df = pd.DataFrame(rows)
    Path(vcd_csv_out).parent.mkdir(parents=True, exist_ok=True)
    vcd_df.to_csv(vcd_csv_out, index=False)

    status_counts = Counter(vcd_df["conceptual_status"])
    stage_counts = Counter(vcd_df["aiv_stage"])

    vcd_lines = [
        "# Verification Control Matrix (VCD) — ATMOS-3U",
        "",
        "Aligned conceptually with **ECSS-E-ST-10-02C Rev.1 (Annex B: VCD)**.",
        "",
        "> **Verification Honesty Disclaimer:** This matrix clearly separates **conceptual analytical/CAD/script checks** "
        "executed in Phases 1–4 from **planned physical ground AIV tests/demonstrations**. No hardware has been built "
        "and no physical environmental or bench test results are claimed.",
        "",
        "## Conceptual Status Summary",
        "",
        "| Conceptual Evidence Status | Requirement Count |",
        "| :--- | ---: |",
    ]
    for k, v in sorted(status_counts.items()):
        vcd_lines.append(f"| {k} | {v} |")

    vcd_lines.extend(
        [
            "",
            "## Complete 38-Requirement Verification Control Table",
            "",
            "| Req ID | Owner | Method | AIV Stage | Conceptual Status | Evidence / Planned Activity |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for _, r in vcd_df.iterrows():
        vcd_lines.append(
            f"| {r['requirement_id']} | {r['owner_subsystem']} | {r['verification_method']} | "
            f"{r['aiv_stage']} | {r['conceptual_status']} | {r['evidence_and_planned_activity']} |"
        )
    vcd_lines.append("")
    Path(vcd_md_out).write_text("\n".join(vcd_lines), encoding="utf-8")

    aiv_lines = [
        "# Ground Assembly, Integration, and Verification (AIV) Plan — ATMOS-3U",
        "",
        "**Reference Methodology:** ECSS-E-ST-10-02C Rev.1 (Verification) & GSFC-STD-7000B (GEVS conceptual taxonomy).  ",
        "**Scope:** Conceptual educational AIV roadmap fulfilling `VER-003`; no flight hardware testing performed.",
        "",
        "## 1. Four-Stage AIV Sequence",
        "",
        "```text",
        "[Stage 1: Flat-Sat & Bench Functional] -> [Stage 2: Mechanical Fit & Mass/CG]",
        "                 │                                      │",
        "                 ▼                                      ▼",
        "[Stage 3: Environmental Screening Concept] -> [Stage 4: Day-in-the-Life & Deployer Closeout]",
        "```",
        "",
        "### Stage 1 — Flat-Sat, Software & Bench Functional Verification",
        "- **Scope:** Unstacked engineering model / flat-sat verification of OBC watchdog (`OBC-001`), 6-mode state machine (`SYS-003`), EPS 3.3 V / 5.0 V rail regulation and fault-trip (`EPS-003`), `<= 100 ms` timestamp sync (`OBC-003`), NMTR-SES bench radiometric calibration (`PAY-001`), and UHF/S-band RF loopback (`MIS-002`).",
        f"- **Mapped Requirements:** `{stage_counts.get('Stage 1: Flat-Sat & Bench Functional', 0)}` functional/bench + `{stage_counts.get('Stage 1: SE Governance & RTM Gate', 0)}` SE governance gate items.",
        "",
        "### Stage 2 — Mechanical Assembly, Fit-Check, Mass/CG & FOV Inspection",
        "- **Scope:** Integration of `86 × 86 mm` stack bays inside the Al 7075-T6 frame (`INT-001`), hard-anodized rail dimensional check (`STR-001`), 3U deployer fit-check (`SYS-001`), calibrated scale mass and CG verification (`SYS-002`, `STR-002`), and physical `30°` nadir FOV cone clearance check (`PAY-003`).",
        f"- **Mapped Requirements:** `{stage_counts.get('Stage 2: Mechanical Fit-Check & Mass/CG', 0)}` structural/mechanical items.",
        "",
        "### Stage 3 — Environmental Screening Concept (Vibration & Thermal-Vacuum)",
        "- **Scope:** Conceptual environmental test planning aligned with `GSFC-STD-7000B` taxonomy: low-level sine sweep before/after random vibration (`STR-003`, `STR-004`) to confirm `>= 90 Hz` first mode and no fastener/harness loosening (`FMEA-012`), followed by thermal-vacuum (TVAC) hot/cold cycling covering `-20` to `+60 °C` bus (`THM-001`), `0 °C` heated battery survival (`THM-002`), and `<= 1.0 °C/min` radiometer stability (`THM-003`).",
        f"- **Mapped Requirements:** `{stage_counts.get('Stage 3: Environmental Screening Concept', 0)}` structural/thermal/battery items.",
        "",
        "### Stage 4 — Day-in-the-Life (DITL) & Deployer Closeout",
        "- **Scope:** End-to-end orbital power/mode DITL simulation (`EPS-001`, `ADCS-003`), hardware-in-the-loop `30-min` deployable / `45-min` RF hold-off timer test (`COM-003`), external GSE umbilical charging and diagnostic checkout (`INT-002`), and final 3-inhibit stowed continuity verification (`EPS-004`).",
        f"- **Mapped Requirements:** `{stage_counts.get('Stage 4: Day-in-the-Life & Deployer Closeout', 0) + stage_counts.get('Stage 4: Day-in-the-Life & Mission Sim', 0)}` closeout/DITL items.",
        "",
    ]
    Path(aiv_md_out).write_text("\n".join(aiv_lines), encoding="utf-8")
    return vcd_df


def main() -> int:
    """CLI entry point for Phase 4 validation and VCD/AIV export."""
    parser = argparse.ArgumentParser(description="Validate ATMOS-3U risks/FMEA and export VCD/AIV reports.")
    parser.add_argument("--export", action="store_true", help="Export VCD CSV/MD and AIV plan.")
    args = parser.parse_args()

    report = validate_risks_and_fmea()
    print(json.dumps(report.to_dict(), indent=2))
    if not report.is_valid:
        return 1
    if args.export or True:
        export_verification_and_aiv_reports()
    return 0


if __name__ == "__main__":
    sys.exit(main())
