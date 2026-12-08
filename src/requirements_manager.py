"""Requirements management and traceability utility for the ATMOS-3U CubeSat project.

Provides loading, schema/structural validation, filtering, coverage summary
generation, and Requirements Traceability Matrix (RTM) export for
`data/requirements/system_requirements.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

MANDATORY_FIELDS: Tuple[str, ...] = (
    "requirement_id",
    "parent_requirement_id",
    "category",
    "requirement_statement",
    "rationale",
    "source",
    "priority",
    "verification_method",
    "acceptance_criteria",
    "status",
    "assumptions",
    "owner_subsystem",
)

VALID_VERIFICATION_METHODS: Set[str] = {
    "Analysis",
    "Inspection",
    "Demonstration",
    "Test",
}

ROOT_PARENT_TOKEN = "NONE"


@dataclass(frozen=True)
class Requirement:
    """Single verifiable system or subsystem requirement."""

    requirement_id: str
    parent_requirement_id: str
    category: str
    requirement_statement: str
    rationale: str
    source: str
    priority: str
    verification_method: str
    acceptance_criteria: str
    status: str
    assumptions: str
    owner_subsystem: str

    @classmethod
    def from_row(cls, row: Dict[str, str]) -> "Requirement":
        """Construct a Requirement from a normalized CSV row dictionary."""
        return cls(
            requirement_id=row.get("requirement_id", "").strip(),
            parent_requirement_id=row.get("parent_requirement_id", "").strip(),
            category=row.get("category", "").strip(),
            requirement_statement=row.get("requirement_statement", "").strip(),
            rationale=row.get("rationale", "").strip(),
            source=row.get("source", "").strip(),
            priority=row.get("priority", "").strip(),
            verification_method=row.get("verification_method", "").strip(),
            acceptance_criteria=row.get("acceptance_criteria", "").strip(),
            status=row.get("status", "").strip(),
            assumptions=row.get("assumptions", "").strip(),
            owner_subsystem=row.get("owner_subsystem", "").strip(),
        )


@dataclass
class ValidationReport:
    """Structured outcome of requirement dataset validation checks."""

    total_rows: int
    missing_columns: List[str] = field(default_factory=list)
    missing_mandatory_fields: List[Tuple[int, str, str]] = field(default_factory=list)
    duplicate_ids: List[str] = field(default_factory=list)
    missing_parents: List[Tuple[str, str]] = field(default_factory=list)
    circular_dependencies: List[List[str]] = field(default_factory=list)
    missing_acceptance_criteria: List[str] = field(default_factory=list)
    invalid_verification_methods: List[Tuple[str, str]] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return True when zero structural or completeness errors exist."""
        return not any(
            (
                self.missing_columns,
                self.missing_mandatory_fields,
                self.duplicate_ids,
                self.missing_parents,
                self.circular_dependencies,
                self.missing_acceptance_criteria,
                self.invalid_verification_methods,
            )
        )

    def to_dict(self) -> Dict[str, object]:
        """Serialize the validation report into JSON-compatible primitives."""
        return {
            "is_valid": self.is_valid,
            "total_rows": self.total_rows,
            "missing_columns": self.missing_columns,
            "missing_mandatory_fields": [
                {"row": row_num, "requirement_id": req_id, "field": field_name}
                for row_num, req_id, field_name in self.missing_mandatory_fields
            ],
            "duplicate_ids": self.duplicate_ids,
            "missing_parents": [
                {"requirement_id": req_id, "parent_requirement_id": parent_id}
                for req_id, parent_id in self.missing_parents
            ],
            "circular_dependencies": self.circular_dependencies,
            "missing_acceptance_criteria": self.missing_acceptance_criteria,
            "invalid_verification_methods": [
                {"requirement_id": req_id, "verification_method": method}
                for req_id, method in self.invalid_verification_methods
            ],
        }


def load_requirements(csv_path: Path | str) -> Tuple[List[Requirement], List[str]]:
    """Load requirements from a CSV file.

    Returns:
        Tuple of (list of Requirement objects, list of CSV header column names).
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Requirements file not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        requirements = [Requirement.from_row(row) for row in reader]
    return requirements, headers


def find_duplicate_ids(requirements: Sequence[Requirement]) -> List[str]:
    """Return sorted unique requirement IDs that appear more than once."""
    counts = Counter(req.requirement_id for req in requirements if req.requirement_id)
    return sorted(req_id for req_id, count in counts.items() if count > 1)


def find_missing_mandatory_fields(
    requirements: Sequence[Requirement],
) -> List[Tuple[int, str, str]]:
    """Return (1-based data row index, requirement_id, field_name) for empty fields."""
    findings: List[Tuple[int, str, str]] = []
    for idx, req in enumerate(requirements, start=1):
        label = req.requirement_id or f"<row-{idx}>"
        for field_name in MANDATORY_FIELDS:
            value = getattr(req, field_name)
            if not value:
                findings.append((idx, label, field_name))
    return findings


def find_missing_parents(requirements: Sequence[Requirement]) -> List[Tuple[str, str]]:
    """Return (requirement_id, parent_requirement_id) where parent ID is missing."""
    known_ids = {req.requirement_id for req in requirements if req.requirement_id}
    missing: List[Tuple[str, str]] = []
    for req in requirements:
        parent_id = req.parent_requirement_id
        if parent_id and parent_id.upper() != ROOT_PARENT_TOKEN and parent_id not in known_ids:
            missing.append((req.requirement_id, parent_id))
    return missing


def find_circular_dependencies(requirements: Sequence[Requirement]) -> List[List[str]]:
    """Detect cycles in the parent_requirement_id dependency graph."""
    parent_map: Dict[str, str] = {}
    for req in requirements:
        if req.requirement_id and req.requirement_id not in parent_map:
            parent_map[req.requirement_id] = req.parent_requirement_id

    # 0 = unvisited, 1 = visiting (on active path), 2 = visited
    state: Dict[str, int] = {}
    cycles: List[List[str]] = []
    seen_cycle_keys: Set[Tuple[str, ...]] = set()

    for start_id in parent_map:
        if state.get(start_id, 0) != 0:
            continue
        path: List[str] = []
        path_index: Dict[str, int] = {}
        current: Optional[str] = start_id

        while current is not None and current in parent_map:
            cur_state = state.get(current, 0)
            if cur_state == 2:
                break
            if cur_state == 1:
                cycle_start = path_index[current]
                cycle = path[cycle_start:] + [current]
                canonical = tuple(sorted(cycle[:-1]))
                if canonical not in seen_cycle_keys:
                    seen_cycle_keys.add(canonical)
                    cycles.append(cycle)
                break

            state[current] = 1
            path_index[current] = len(path)
            path.append(current)

            parent_id = parent_map[current]
            if not parent_id or parent_id.upper() == ROOT_PARENT_TOKEN:
                break
            current = parent_id

        for node in path:
            state[node] = 2

    return cycles


def find_missing_acceptance_criteria(requirements: Sequence[Requirement]) -> List[str]:
    """Return requirement IDs lacking non-empty acceptance criteria."""
    return [
        req.requirement_id or f"<row-{idx}>"
        for idx, req in enumerate(requirements, start=1)
        if not req.acceptance_criteria
    ]


def find_invalid_verification_methods(
    requirements: Sequence[Requirement],
) -> List[Tuple[str, str]]:
    """Return (requirement_id, method) for unsupported verification methods."""
    invalid: List[Tuple[str, str]] = []
    for idx, req in enumerate(requirements, start=1):
        method = req.verification_method
        if method and method not in VALID_VERIFICATION_METHODS:
            invalid.append((req.requirement_id or f"<row-{idx}>", method))
    return invalid


def validate_requirements(
    requirements: Sequence[Requirement],
    headers: Optional[Sequence[str]] = None,
) -> ValidationReport:
    """Run all schema, reference, cycle, and completeness checks."""
    missing_columns: List[str] = []
    if headers is not None:
        header_set = set(headers)
        missing_columns = [col for col in MANDATORY_FIELDS if col not in header_set]

    return ValidationReport(
        total_rows=len(requirements),
        missing_columns=missing_columns,
        missing_mandatory_fields=find_missing_mandatory_fields(requirements),
        duplicate_ids=find_duplicate_ids(requirements),
        missing_parents=find_missing_parents(requirements),
        circular_dependencies=find_circular_dependencies(requirements),
        missing_acceptance_criteria=find_missing_acceptance_criteria(requirements),
        invalid_verification_methods=find_invalid_verification_methods(requirements),
    )


def filter_by_subsystem(
    requirements: Sequence[Requirement], subsystem: str
) -> List[Requirement]:
    """Filter requirements by owner_subsystem (case-insensitive match)."""
    target = subsystem.strip().casefold()
    return [req for req in requirements if req.owner_subsystem.casefold() == target]


def filter_by_verification_method(
    requirements: Sequence[Requirement], verification_method: str
) -> List[Requirement]:
    """Filter requirements by verification_method (case-insensitive match)."""
    target = verification_method.strip().casefold()
    return [
        req for req in requirements if req.verification_method.casefold() == target
    ]


def generate_coverage_summary(requirements: Sequence[Requirement]) -> Dict[str, object]:
    """Compute counts and coverage statistics across categories, subsystems, and methods."""
    total = len(requirements)
    by_category = dict(sorted(Counter(req.category for req in requirements).items()))
    by_subsystem = dict(
        sorted(Counter(req.owner_subsystem for req in requirements).items())
    )
    by_verification = dict(
        sorted(Counter(req.verification_method for req in requirements).items())
    )
    by_priority = dict(sorted(Counter(req.priority for req in requirements).items()))
    by_status = dict(sorted(Counter(req.status for req in requirements).items()))

    root_count = sum(
        1
        for req in requirements
        if req.parent_requirement_id.upper() == ROOT_PARENT_TOKEN
    )
    with_acceptance = sum(1 for req in requirements if bool(req.acceptance_criteria))
    with_valid_ver = sum(
        1
        for req in requirements
        if req.verification_method in VALID_VERIFICATION_METHODS
    )

    return {
        "total_requirements": total,
        "root_requirements": root_count,
        "derived_requirements": total - root_count,
        "acceptance_criteria_coverage_pct": round(
            (with_acceptance / total * 100.0) if total else 0.0, 2
        ),
        "verification_method_coverage_pct": round(
            (with_valid_ver / total * 100.0) if total else 0.0, 2
        ),
        "by_category": by_category,
        "by_owner_subsystem": by_subsystem,
        "by_verification_method": by_verification,
        "by_priority": by_priority,
        "by_status": by_status,
    }


def _trace_chain(
    req_id: str, parent_map: Dict[str, str]
) -> List[str]:
    """Build root-to-requirement trace chain, stopping cleanly on missing/cyclic links."""
    chain: List[str] = []
    visited: Set[str] = set()
    current: Optional[str] = req_id
    while current and current not in visited and current in parent_map:
        visited.add(current)
        chain.append(current)
        parent = parent_map[current]
        if not parent or parent.upper() == ROOT_PARENT_TOKEN:
            break
        current = parent
    chain.reverse()
    return chain


def build_traceability_rows(
    requirements: Sequence[Requirement],
) -> List[Dict[str, str]]:
    """Build structured Requirements Traceability Matrix (RTM) rows."""
    parent_map = {
        req.requirement_id: req.parent_requirement_id
        for req in requirements
        if req.requirement_id
    }
    children_map: Dict[str, List[str]] = defaultdict(list)
    for req in requirements:
        if (
            req.parent_requirement_id
            and req.parent_requirement_id.upper() != ROOT_PARENT_TOKEN
        ):
            children_map[req.parent_requirement_id].append(req.requirement_id)

    rtm_rows: List[Dict[str, str]] = []
    for req in requirements:
        chain = _trace_chain(req.requirement_id, parent_map)
        children = sorted(children_map.get(req.requirement_id, []))
        rtm_rows.append(
            {
                "requirement_id": req.requirement_id,
                "parent_requirement_id": req.parent_requirement_id,
                "child_requirement_ids": "; ".join(children) if children else "NONE",
                "trace_path": " -> ".join(chain),
                "trace_depth": str(len(chain)),
                "category": req.category,
                "owner_subsystem": req.owner_subsystem,
                "source": req.source,
                "priority": req.priority,
                "verification_method": req.verification_method,
                "acceptance_criteria": req.acceptance_criteria,
                "status": req.status,
                "planned_verification_phase": "Phase 4 (Conceptual AIV Planning)",
            }
        )
    return rtm_rows


def export_rtm_csv(
    requirements: Sequence[Requirement], output_path: Path | str
) -> Path:
    """Export preliminary Requirements Traceability Matrix as CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_traceability_rows(requirements)
    fieldnames = (
        list(rows[0].keys())
        if rows
        else [
            "requirement_id",
            "parent_requirement_id",
            "child_requirement_ids",
            "trace_path",
            "trace_depth",
            "category",
            "owner_subsystem",
            "source",
            "priority",
            "verification_method",
            "acceptance_criteria",
            "status",
            "planned_verification_phase",
        ]
    )
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def export_rtm_markdown(
    requirements: Sequence[Requirement], output_path: Path | str
) -> Path:
    """Export preliminary Requirements Traceability Matrix as a Markdown report."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_traceability_rows(requirements)
    summary = generate_coverage_summary(requirements)

    lines: List[str] = [
        "# Preliminary Requirements Traceability Matrix (RTM) — ATMOS-3U",
        "",
        "This preliminary RTM is generated directly from "
        "[system_requirements.csv](../data/requirements/system_requirements.csv) "
        "using [requirements_manager.py](../src/requirements_manager.py).",
        "",
        "> **Note:** Verification status is `Baseline (Planned)` for Phase 1. "
        "No fabricated test results or flight compliance claims are recorded.",
        "",
        "## Coverage Summary",
        "",
        f"- **Total Requirements:** {summary['total_requirements']}",
        f"- **Root Mission Requirements:** {summary['root_requirements']}",
        f"- **Derived Requirements:** {summary['derived_requirements']}",
        f"- **Acceptance Criteria Coverage:** {summary['acceptance_criteria_coverage_pct']}%",
        f"- **Valid Verification Method Coverage:** {summary['verification_method_coverage_pct']}%",
        "",
        "### Distribution by Verification Method",
        "",
        "| Verification Method | Count |",
        "| :--- | ---: |",
    ]
    for method, count in summary["by_verification_method"].items():  # type: ignore[union-attr]
        lines.append(f"| {method} | {count} |")

    lines.extend(
        [
            "",
            "## Traceability Matrix",
            "",
            "| Req ID | Parent ID | Child IDs | Trace Path | Category | Owner | Source | Verification | Acceptance Criteria | Status |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )

    for row in rows:
        escaped_criteria = row["acceptance_criteria"].replace("|", "\\|")
        escaped_source = row["source"].replace("|", "\\|")
        lines.append(
            "| {req_id} | {parent} | {children} | {trace} | {cat} | {owner} | {src} | {ver} | {crit} | {status} |".format(
                req_id=row["requirement_id"],
                parent=row["parent_requirement_id"],
                children=row["child_requirement_ids"],
                trace=row["trace_path"],
                cat=row["category"],
                owner=row["owner_subsystem"],
                src=escaped_source,
                ver=row["verification_method"],
                crit=escaped_criteria,
                status=row["status"],
            )
        )

    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="ATMOS-3U CubeSat Requirements Validation and Traceability CLI"
    )
    parser.add_argument(
        "--input",
        default="data/requirements/system_requirements.csv",
        help="Path to the system requirements CSV file.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Run structural, reference, cycle, and completeness validation.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print requirement coverage summary as JSON.",
    )
    parser.add_argument(
        "--subsystem",
        help="Filter requirements by owner_subsystem (case-insensitive).",
    )
    parser.add_argument(
        "--verification-method",
        help="Filter requirements by verification_method (case-insensitive).",
    )
    parser.add_argument(
        "--export-rtm-csv",
        help="Export preliminary RTM to the specified CSV path.",
    )
    parser.add_argument(
        "--export-rtm-md",
        help="Export preliminary RTM to the specified Markdown path.",
    )
    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    """CLI entry point returning 0 on success or 1 on validation failure."""
    parser = _build_arg_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    requirements, headers = load_requirements(args.input)
    run_all_default = not any(
        (
            args.validate,
            args.summary,
            args.subsystem,
            args.verification_method,
            args.export_rtm_csv,
            args.export_rtm_md,
        )
    )

    exit_code = 0

    if args.validate or run_all_default:
        report = validate_requirements(requirements, headers=headers)
        print("=== Requirements Validation Report ===")
        print(json.dumps(report.to_dict(), indent=2))
        if not report.is_valid:
            exit_code = 1

    if args.summary or run_all_default:
        summary = generate_coverage_summary(requirements)
        print("=== Requirements Coverage Summary ===")
        print(json.dumps(summary, indent=2))

    if args.subsystem or args.verification_method:
        filtered = requirements
        if args.subsystem:
            filtered = filter_by_subsystem(filtered, args.subsystem)
        if args.verification_method:
            filtered = filter_by_verification_method(filtered, args.verification_method)
        print(f"=== Filtered Requirements ({len(filtered)}) ===")
        for req in filtered:
            print(
                f"{req.requirement_id} | {req.owner_subsystem} | {req.verification_method} | {req.requirement_statement}"
            )

    if args.export_rtm_csv:
        csv_out = export_rtm_csv(requirements, args.export_rtm_csv)
        print(f"Exported RTM CSV to: {csv_out}")

    if args.export_rtm_md:
        md_out = export_rtm_markdown(requirements, args.export_rtm_md)
        print(f"Exported RTM Markdown to: {md_out}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
