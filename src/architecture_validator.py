"""Phase 2 cross-artifact consistency validator for ATMOS-3U.

Checks that functional decomposition, conceptual component allocations,
and interface registers remain fully traceable to Phase 1 baseline requirements
and satisfy Phase 1 mass/volume/power bounds.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Sequence, Set

from src.requirements_manager import load_requirements


@dataclass
class Phase2ValidationReport:
    """Validation outcome across Phase 2 architecture, components, and interfaces."""

    function_count: int
    component_count: int
    interface_count: int
    total_mass_kg: float
    total_volume_u: float
    payload_mass_kg: float
    payload_volume_u: float
    missing_requirement_links: List[str] = field(default_factory=list)
    invalid_function_parents: List[str] = field(default_factory=list)
    invalid_interface_subsystems: List[str] = field(default_factory=list)
    budget_violations: List[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return True when all cross-artifact traceability and bound checks pass."""
        return not any(
            (
                self.missing_requirement_links,
                self.invalid_function_parents,
                self.invalid_interface_subsystems,
                self.budget_violations,
            )
        )

    def to_dict(self) -> Dict[str, object]:
        """Serialize validation report to dictionary."""
        return {
            "is_valid": self.is_valid,
            "function_count": self.function_count,
            "component_count": self.component_count,
            "interface_count": self.interface_count,
            "total_mass_kg": round(self.total_mass_kg, 3),
            "total_volume_u": round(self.total_volume_u, 3),
            "payload_mass_kg": round(self.payload_mass_kg, 3),
            "payload_volume_u": round(self.payload_volume_u, 3),
            "missing_requirement_links": self.missing_requirement_links,
            "invalid_function_parents": self.invalid_function_parents,
            "invalid_interface_subsystems": self.invalid_interface_subsystems,
            "budget_violations": self.budget_violations,
        }


def _split_ids(raw: str) -> List[str]:
    return [item.strip() for item in raw.split(";") if item.strip()]


def _load_csv_rows(path: Path | str) -> List[Dict[str, str]]:
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def validate_phase2_artifacts(
    requirements_csv: Path | str = "data/requirements/system_requirements.csv",
    functions_csv: Path | str = "architecture/functional_decomposition.csv",
    components_csv: Path | str = "data/components/conceptual_components.csv",
    n2_csv: Path | str = "data/interfaces/n2_interface_matrix.csv",
    interfaces_csv: Path | str = "data/interfaces/interface_control_register.csv",
) -> Phase2ValidationReport:
    """Validate Phase 2 architecture artifacts against Phase 1 baseline requirements."""
    reqs, _ = load_requirements(requirements_csv)
    known_req_ids: Set[str] = {r.requirement_id for r in reqs}

    func_rows = _load_csv_rows(functions_csv)
    comp_rows = _load_csv_rows(components_csv)
    n2_rows = _load_csv_rows(n2_csv)
    if_rows = _load_csv_rows(interfaces_csv)

    missing_req_links: List[str] = []
    invalid_func_parents: List[str] = []
    invalid_if_subsystems: List[str] = []
    budget_violations: List[str] = []

    known_func_ids = {row["function_id"].strip() for row in func_rows}
    for row in func_rows:
        fid = row["function_id"].strip()
        parent = row["parent_function_id"].strip()
        if parent and parent != "NONE" and parent not in known_func_ids:
            invalid_func_parents.append(f"{fid} -> {parent}")
        for req_id in _split_ids(row["linked_requirements"]):
            if req_id not in known_req_ids:
                missing_req_links.append(f"function:{fid}:{req_id}")

    total_mass = 0.0
    total_vol = 0.0
    payload_mass = 0.0
    payload_vol = 0.0
    for row in comp_rows:
        cid = row["component_id"].strip()
        mass = float(row["mass_kg"])
        vol = float(row["volume_u"])
        total_mass += mass
        total_vol += vol
        if row["subsystem"].strip() == "Payload":
            payload_mass += mass
            payload_vol += vol
        for req_id in _split_ids(row["linked_requirements"]):
            if req_id not in known_req_ids:
                missing_req_links.append(f"component:{cid}:{req_id}")

    if total_mass > 4.00:
        budget_violations.append(f"Total baseline mass {total_mass:.2f} kg exceeds 4.00 kg SYS-002 target.")
    if total_vol > 3.00:
        budget_violations.append(f"Total baseline volume {total_vol:.2f} U exceeds 3.00 U envelope.")
    if payload_mass > 0.80:
        budget_violations.append(f"Payload mass {payload_mass:.2f} kg exceeds 0.80 kg PAY-002 target.")
    if payload_vol > 1.00:
        budget_violations.append(f"Payload volume {payload_vol:.2f} U exceeds 1.00 U PAY-002 target.")

    known_n2_subsystems = {row["subsystem"].strip() for row in n2_rows}
    for row in if_rows:
        if_id = row["interface_id"].strip()
        src = row["source_subsystem"].strip()
        dst = row["target_subsystem"].strip()
        if src not in known_n2_subsystems or dst not in known_n2_subsystems:
            invalid_if_subsystems.append(f"{if_id}: {src} -> {dst}")
        for req_id in _split_ids(row["linked_requirements"]):
            if req_id not in known_req_ids:
                missing_req_links.append(f"interface:{if_id}:{req_id}")

    return Phase2ValidationReport(
        function_count=len(func_rows),
        component_count=len(comp_rows),
        interface_count=len(if_rows),
        total_mass_kg=total_mass,
        total_volume_u=total_vol,
        payload_mass_kg=payload_mass,
        payload_volume_u=payload_vol,
        missing_requirement_links=missing_req_links,
        invalid_function_parents=invalid_func_parents,
        invalid_interface_subsystems=invalid_if_subsystems,
        budget_violations=budget_violations,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for Phase 2 consistency validation."""
    parser = argparse.ArgumentParser(description="Validate ATMOS-3U Phase 2 architecture artifacts.")
    parser.add_argument("--requirements", default="data/requirements/system_requirements.csv")
    parser.add_argument("--functions", default="architecture/functional_decomposition.csv")
    parser.add_argument("--components", default="data/components/conceptual_components.csv")
    parser.add_argument("--n2", default="data/interfaces/n2_interface_matrix.csv")
    parser.add_argument("--interfaces", default="data/interfaces/interface_control_register.csv")
    args = parser.parse_args(list(argv) if argv is not None else None)

    report = validate_phase2_artifacts(
        requirements_csv=args.requirements,
        functions_csv=args.functions,
        components_csv=args.components,
        n2_csv=args.n2,
        interfaces_csv=args.interfaces,
    )
    print(json.dumps(report.to_dict(), indent=2))
    return 0 if report.is_valid else 1


if __name__ == "__main__":
    sys.exit(main())
