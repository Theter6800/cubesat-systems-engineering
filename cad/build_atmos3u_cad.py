"""Parametric FreeCAD 3D mechanical packaging generator for ATMOS-3U.

Intended to be executed headless via FreeCADCmd:
    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_atmos3u_cad.py

Constructs the 3U primary structure, 4 corner deployer rails, internal subsystem
stack bays, stowed solar wing envelopes, nadir optical aperture, and 30-deg
nadir optical FOV clearance cone, then exports `.FCStd`, `.step`, and a JSON
geometric verification summary.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import FreeCAD as App
import Part

# Geometric constants (mm) aligned with Cal Poly CDS Rev. 14.1 and Phase 1/2 baseline
ENV_X_MM = 100.0
ENV_Y_MM = 100.0
ENV_Z_MM = 340.5
RAIL_WIDTH_MM = 8.5
PANEL_THICKNESS_MM = 2.0
BODY_OUTER_XY_MM = 96.0  # Leaves 2.0 mm rail step from 96 mm body to 100 mm rail face
STACK_XY_MM = 86.0       # Internal module footprint (>= 5.0 mm inside 96 mm body, >= 7.0 mm inside 100 mm deployer)
WALL_THICKNESS_MM = 2.0
END_PLATE_THICK_MM = 5.0
WING_THICK_MM = 4.0      # Stowed solar wing thickness inside 6.5 mm CDS protrusion limit
FOV_FULL_ANGLE_DEG = 30.0


def _make_centered_box(
    length_x: float, width_y: float, height_z: float, z_min: float, x_center: float = 0.0, y_center: float = 0.0
) -> Part.Shape:
    """Create a Part.Shape box centered at (x_center, y_center) starting at z_min."""
    return Part.makeBox(
        length_x,
        width_y,
        height_z,
        App.Vector(x_center - length_x / 2.0, y_center - width_y / 2.0, z_min),
    )


def build_cad_assembly(output_dir: Path) -> Dict[str, object]:
    """Build the ATMOS-3U FreeCAD assembly and run geometric verification checks."""
    output_dir.mkdir(parents=True, exist_ok=True)
    doc = App.newDocument("ATMOS_3U_Assembly")

    shapes_for_fov_check: List[Part.Shape] = []
    bay_records: List[Dict[str, object]] = []

    # 1. Four Corner Deployer Rails (100 x 100 x 340.5 mm outer envelope)
    rail_offset = ENV_X_MM / 2.0 - RAIL_WIDTH_MM / 2.0
    rail_shapes: List[Part.Shape] = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            rail = _make_centered_box(
                RAIL_WIDTH_MM,
                RAIL_WIDTH_MM,
                ENV_Z_MM,
                z_min=0.0,
                x_center=sx * rail_offset,
                y_center=sy * rail_offset,
            )
            rail_shapes.append(rail)

    rails_compound = Part.makeCompound(rail_shapes)
    rails_obj = doc.addObject("Part::Feature", "DeployerRails_4x")
    rails_obj.Shape = rails_compound
    shapes_for_fov_check.extend(rail_shapes)

    # 2. Nadir End Plate (Z = 4..9 mm) with Circular Radiometer Aperture Cutout (R = 26 mm)
    nadir_plate_raw = _make_centered_box(
        BODY_OUTER_XY_MM, BODY_OUTER_XY_MM, END_PLATE_THICK_MM, z_min=4.0
    )
    aperture_cut = Part.makeCylinder(
        26.0, END_PLATE_THICK_MM + 2.0, App.Vector(0.0, 0.0, 3.0)
    )
    nadir_plate = nadir_plate_raw.cut(aperture_cut)
    nadir_obj = doc.addObject("Part::Feature", "NadirEndPlate_Aperture")
    nadir_obj.Shape = nadir_plate
    shapes_for_fov_check.append(nadir_plate)

    # 3. Zenith End Plate (Z = 331.5..336.5 mm)
    zenith_plate = _make_centered_box(
        BODY_OUTER_XY_MM,
        BODY_OUTER_XY_MM,
        END_PLATE_THICK_MM,
        z_min=ENV_Z_MM - 4.0 - END_PLATE_THICK_MM,
    )
    zenith_obj = doc.addObject("Part::Feature", "ZenithEndPlate")
    zenith_obj.Shape = zenith_plate
    shapes_for_fov_check.append(zenith_plate)

    # 4. Stowed Dual 3U Hinged Solar Wings on +X and -X Faces (protruding 4.5 mm from +/-50 mm rail face? Wait:
    #    Body panel is at +/-48 mm, rail face at +/-50 mm. Placing stowed wing from +/-50.5 to +/-54.5 mm
    #    gives 4.5 mm protrusion normal to the rail plane <= 6.5 mm CDS Rev. 14.1 limit!)
    wing_span_y = 82.0
    wing_len_z = 310.0
    wing_z_min = 15.0
    wing_shapes: List[Part.Shape] = []
    for sx in (-1.0, 1.0):
        wing = _make_centered_box(
            WING_THICK_MM,
            wing_span_y,
            wing_len_z,
            z_min=wing_z_min,
            x_center=sx * (ENV_X_MM / 2.0 + 0.5 + WING_THICK_MM / 2.0),
            y_center=0.0,
        )
        wing_shapes.append(wing)
    wings_obj = doc.addObject("Part::Feature", "StowedDeployableSolarWings_2x")
    wings_obj.Shape = Part.makeCompound(wing_shapes)
    shapes_for_fov_check.extend(wing_shapes)

    # 5. Internal Subsystem Stack Bays (86 x 86 mm footprint, >= 7.0 mm from +/-50 mm deployer boundary)
    bays: List[Tuple[str, float, float, str]] = [
        ("Bay1_Payload_NMTR_SES", 11.0, 96.0, "CMP-PAY-01; CMP-PAY-02"),
        ("Bay2_ADCS_Suite", 113.0, 58.0, "CMP-ADCS-01"),
        ("Bay3_OBC_MassMemory", 177.0, 22.0, "CMP-OBC-01"),
        ("Bay4_EPS_BatteryPack", 205.0, 52.0, "CMP-EPS-01; CMP-EPS-02"),
        ("Bay5_COM_UHF_SBand", 263.0, 46.0, "CMP-COM-01; CMP-COM-02"),
        ("Bay6_GSE_Harness_Interface", 313.0, 14.0, "CMP-INT-01"),
    ]
    internal_shapes: List[Part.Shape] = []
    for name, z_start, height_z, comp_ids in bays:
        box = _make_centered_box(STACK_XY_MM, STACK_XY_MM, height_z, z_min=z_start)
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = box
        internal_shapes.append(box)
        shapes_for_fov_check.append(box)
        bb = box.BoundBox
        bay_records.append(
            {
                "bay_name": name,
                "components": comp_ids,
                "z_min_mm": round(bb.ZMin, 2),
                "z_max_mm": round(bb.ZMax, 2),
                "z_center_mm": round((bb.ZMin + bb.ZMax) / 2.0, 2),
                "footprint_xy_mm": [STACK_XY_MM, STACK_XY_MM],
                "min_clearance_to_deployer_wall_mm": round(
                    (ENV_X_MM - STACK_XY_MM) / 2.0, 2
                ),
            }
        )

    # 6. Nadir 30-deg Full-Cone Optical FOV Envelope (starting at Z = 9.0 mm aperture exit, extending -Z 150 mm)
    #    At Z = 9 mm, aperture radius <= 24 mm; expanding along -Z at half-angle 15 deg
    half_angle_rad = math.radians(FOV_FULL_ANGLE_DEG / 2.0)
    cone_len_mm = 150.0
    r_top = 18.0  # Optical entrance pupil radius inside 26 mm aperture cutout
    r_bot = r_top + cone_len_mm * math.tan(half_angle_rad)
    # Part.makeCone(radius1, radius2, height, pnt, dir)
    fov_cone = Part.makeCone(
        r_top,
        r_bot,
        cone_len_mm,
        App.Vector(0.0, 0.0, 9.0),
        App.Vector(0.0, 0.0, -1.0),
    )
    fov_obj = doc.addObject("Part::Feature", "Nadir_30deg_Optical_FOV_Cone")
    fov_obj.Shape = fov_cone

    # Check boolean intersection volume between FOV cone and all spacecraft solids
    intersection_volume_mm3 = 0.0
    for shape in shapes_for_fov_check:
        common = fov_cone.common(shape)
        intersection_volume_mm3 += float(common.Volume)

    # Check overall stowed bounding box (excluding FOV cone)
    all_stowed = Part.makeCompound(shapes_for_fov_check)
    stowed_bb = all_stowed.BoundBox
    rails_bb = rails_compound.BoundBox

    # Check internal module-to-module minimum gaps along Z
    min_interbay_gap_mm = min(
        bay_records[i + 1]["z_min_mm"] - bay_records[i]["z_max_mm"]
        for i in range(len(bay_records) - 1)
    )

    doc.recompute()

    fcstd_path = output_dir / "atmos3u_3u_assembly.FCStd"
    step_path = output_dir / "atmos3u_3u_assembly.step"
    doc.saveAs(str(fcstd_path))
    Part.export([rails_obj, nadir_obj, zenith_obj, wings_obj] + [doc.getObject(b[0]) for b in bays], str(step_path))

    protrusion_x_mm = (stowed_bb.XMax - ENV_X_MM / 2.0)
    verification = {
        "freecad_version": ".".join(str(x) for x in App.Version()[:3]),
        "fcstd_file": str(fcstd_path),
        "step_file": str(step_path),
        "rails_envelope_mm": {
            "x_span": round(rails_bb.XLength, 3),
            "y_span": round(rails_bb.YLength, 3),
            "z_span": round(rails_bb.ZLength, 3),
            "cds_compliant_100x100x340_5": (
                abs(rails_bb.XLength - 100.0) < 1e-3
                and abs(rails_bb.YLength - 100.0) < 1e-3
                and abs(rails_bb.ZLength - 340.5) < 1e-3
            ),
        },
        "stowed_max_protrusion_mm": round(protrusion_x_mm, 3),
        "protrusion_within_6_5mm_cds": protrusion_x_mm <= 6.5,
        "min_internal_clearance_to_deployer_wall_mm": round(
            (ENV_X_MM - STACK_XY_MM) / 2.0, 3
        ),
        "clearance_meets_int_001_2mm": ((ENV_X_MM - STACK_XY_MM) / 2.0) >= 2.0,
        "min_interbay_z_gap_mm": round(min_interbay_gap_mm, 3),
        "nadir_fov_cone_intersection_mm3": round(intersection_volume_mm3, 6),
        "nadir_fov_unobstructed_pay_003": intersection_volume_mm3 < 1e-4,
        "bays": bay_records,
    }

    report_path = output_dir / "cad_geometry_verification.json"
    report_path.write_text(json.dumps(verification, indent=2), encoding="utf-8")
    return verification


if __name__ in ("__main__", "build_atmos3u_cad"):
    out_dir = Path(__file__).resolve().parent
    result = build_cad_assembly(out_dir)
    print(json.dumps(result, indent=2))
