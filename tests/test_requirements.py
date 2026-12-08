"""Automated Pytest verification suite for the ATMOS-3U requirements dataset and utility."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Dict, List

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.requirements_manager import (
    MANDATORY_FIELDS,
    Requirement,
    export_rtm_csv,
    export_rtm_markdown,
    filter_by_subsystem,
    filter_by_verification_method,
    generate_coverage_summary,
    load_requirements,
    main,
    validate_requirements,
)

BASELINE_CSV = REPO_ROOT / "data" / "requirements" / "system_requirements.csv"


def _write_csv(path: Path, rows: List[Dict[str, str]], fieldnames: List[str] | None = None) -> Path:
    cols = fieldnames or list(MANDATORY_FIELDS)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)
    return path


def _make_row(**overrides: str) -> Dict[str, str]:
    base = {
        "requirement_id": "MIS-001",
        "parent_requirement_id": "NONE",
        "category": "Mission",
        "requirement_statement": "The spacecraft shall operate for 1.0 year in LEO.",
        "rationale": "Mission longevity target.",
        "source": "Mission Objective OBJ-1",
        "priority": "High",
        "verification_method": "Analysis",
        "acceptance_criteria": "Power and lifetime analysis confirms 1.0 year operation.",
        "status": "Baseline",
        "assumptions": "Assumed 500 km SSO baseline.",
        "owner_subsystem": "Mission",
    }
    base.update(overrides)
    return base


def test_baseline_requirements_file_loads_and_validates() -> None:
    """Verify the baseline Phase 1 requirements CSV loads cleanly with zero validation errors."""
    requirements, headers = load_requirements(BASELINE_CSV)
    assert 30 <= len(requirements) <= 40
    report = validate_requirements(requirements, headers=headers)
    assert report.is_valid, f"Unexpected validation errors: {report.to_dict()}"

    summary = generate_coverage_summary(requirements)
    assert summary["total_requirements"] == len(requirements)
    assert summary["acceptance_criteria_coverage_pct"] == 100.0
    assert summary["verification_method_coverage_pct"] == 100.0


def test_duplicate_id_detection(tmp_path: Path) -> None:
    """Duplicate requirement IDs must be detected and fail validation."""
    csv_path = _write_csv(
        tmp_path / "dup.csv",
        [
            _make_row(requirement_id="MIS-001"),
            _make_row(requirement_id="MIS-001", owner_subsystem="System"),
        ],
    )
    reqs, headers = load_requirements(csv_path)
    report = validate_requirements(reqs, headers=headers)
    assert not report.is_valid
    assert report.duplicate_ids == ["MIS-001"]


def test_missing_mandatory_fields_detection(tmp_path: Path) -> None:
    """Empty mandatory fields and missing header columns must be flagged."""
    csv_path = _write_csv(
        tmp_path / "missing_field.csv",
        [_make_row(requirement_id="SYS-001", rationale="")],
    )
    reqs, headers = load_requirements(csv_path)
    report = validate_requirements(reqs, headers=headers)
    assert not report.is_valid
    assert (1, "SYS-001", "rationale") in report.missing_mandatory_fields

    # Also check missing CSV column header detection
    reduced_cols = [c for c in MANDATORY_FIELDS if c != "assumptions"]
    bad_header_csv = _write_csv(
        tmp_path / "missing_col.csv",
        [{k: v for k, v in _make_row().items() if k != "assumptions"}],
        fieldnames=reduced_cols,
    )
    reqs2, headers2 = load_requirements(bad_header_csv)
    report2 = validate_requirements(reqs2, headers=headers2)
    assert not report2.is_valid
    assert "assumptions" in report2.missing_columns


def test_invalid_parent_requirement_reference(tmp_path: Path) -> None:
    """References to non-existent parent requirement IDs must be detected."""
    csv_path = _write_csv(
        tmp_path / "bad_parent.csv",
        [
            _make_row(requirement_id="MIS-001", parent_requirement_id="NONE"),
            _make_row(requirement_id="STR-001", parent_requirement_id="SYS-999"),
        ],
    )
    reqs, headers = load_requirements(csv_path)
    report = validate_requirements(reqs, headers=headers)
    assert not report.is_valid
    assert report.missing_parents == [("STR-001", "SYS-999")]


def test_circular_dependency_detection(tmp_path: Path) -> None:
    """Direct self-cycles and multi-node cycles must be detected."""
    csv_path = _write_csv(
        tmp_path / "cycle.csv",
        [
            _make_row(requirement_id="SYS-001", parent_requirement_id="STR-001"),
            _make_row(requirement_id="STR-001", parent_requirement_id="EPS-001"),
            _make_row(requirement_id="EPS-001", parent_requirement_id="SYS-001"),
            _make_row(requirement_id="VER-001", parent_requirement_id="VER-001"),
        ],
    )
    reqs, headers = load_requirements(csv_path)
    report = validate_requirements(reqs, headers=headers)
    assert not report.is_valid
    assert len(report.circular_dependencies) == 2


def test_missing_acceptance_criteria_detection(tmp_path: Path) -> None:
    """Missing acceptance criteria must be caught explicitly."""
    csv_path = _write_csv(
        tmp_path / "missing_ac.csv",
        [_make_row(requirement_id="EPS-001", acceptance_criteria="   ")],
    )
    reqs, headers = load_requirements(csv_path)
    report = validate_requirements(reqs, headers=headers)
    assert not report.is_valid
    assert report.missing_acceptance_criteria == ["EPS-001"]


def test_subsystem_and_verification_filtering() -> None:
    """Filtering by subsystem and verification method must be case-insensitive and accurate."""
    reqs, _ = load_requirements(BASELINE_CSV)
    eps_reqs = filter_by_subsystem(reqs, "eps")
    assert len(eps_reqs) == 4
    assert all(r.owner_subsystem == "EPS" for r in eps_reqs)

    test_reqs = filter_by_verification_method(reqs, "test")
    assert len(test_reqs) >= 4
    assert all(r.verification_method == "Test" for r in test_reqs)


def test_traceability_matrix_generation_and_cli(tmp_path: Path) -> None:
    """Verify RTM CSV/Markdown export and CLI exit code behavior."""
    reqs, _ = load_requirements(BASELINE_CSV)
    rtm_csv = export_rtm_csv(reqs, tmp_path / "rtm.csv")
    rtm_md = export_rtm_markdown(reqs, tmp_path / "rtm.md")

    assert rtm_csv.exists()
    assert rtm_md.exists()

    with rtm_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(reqs)
    mis_003 = next(r for r in rows if r["requirement_id"] == "MIS-003")
    assert "SYS-001" in mis_003["child_requirement_ids"]
    str_004 = next(r for r in rows if r["requirement_id"] == "STR-004")
    assert str_004["trace_path"] == "MIS-003 -> SYS-002 -> STR-003 -> STR-004"

    md_text = rtm_md.read_text(encoding="utf-8")
    assert "Preliminary Requirements Traceability Matrix (RTM)" in md_text
    assert "MIS-003 -> SYS-002 -> STR-003 -> STR-004" in md_text

    # CLI returns 0 on valid baseline and 1 on invalid dataset
    assert main(["--input", str(BASELINE_CSV), "--validate"]) == 0
    bad_csv = _write_csv(
        tmp_path / "cli_bad.csv",
        [_make_row(requirement_id="MIS-001", acceptance_criteria="")],
    )
    assert main(["--input", str(bad_csv), "--validate"]) == 1
