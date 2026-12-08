"""Export exploded FreeCAD 3U assembly and OpenCASCADE tessellated meshes for rendering.

Run via FreeCADCmd:
    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/export_exploded_and_meshes.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import FreeCAD as App
import Part


def _tessellate_shape(shape: Part.Shape, deflection: float = 0.25) -> Dict[str, object]:
    """Tessellate an OpenCASCADE Part.Shape into vertices, triangles, and feature edges."""
    verts, tris = shape.tessellate(deflection)
    edge_polylines: List[List[List[float]]] = []
    for edge in shape.Edges:
        pts = edge.discretize(Deflection=0.4)
        if len(pts) >= 2:
            edge_polylines.append([[round(p.x, 3), round(p.y, 3), round(p.z, 3)] for p in pts])
    return {
        "vertices": [[round(v.x, 3), round(v.y, 3), round(v.z, 3)] for v in verts],
        "triangles": [list(t) for t in tris],
        "edges": edge_polylines,
    }


def build_exploded_and_export_meshes(cad_dir: Path) -> Path:
    """Create exploded FreeCAD assembly and export tessellated meshes for both views."""
    assembled_doc = App.openDocument(str(cad_dir / "atmos3u_3u_assembly.FCStd"))

    assembled_meshes: Dict[str, Dict[str, object]] = {}
    for obj in assembled_doc.Objects:
        if hasattr(obj, "Shape") and not obj.Shape.isNull():
            assembled_meshes[obj.Name] = _tessellate_shape(obj.Shape)

    # Create exploded assembly document with clear axial (Z) and lateral (+/-X) separation
    exploded_doc = App.newDocument("ATMOS_3U_Exploded_Assembly")

    # Exploded translation offsets (dx, dy, dz) in mm
    offsets: Dict[str, Tuple[float, float, float]] = {
        "Nadir_30deg_Optical_FOV_Cone": (0.0, 0.0, -75.0),
        "NadirEndPlate_Aperture": (0.0, 0.0, -55.0),
        "Bay1_Payload_NMTR_SES": (0.0, 0.0, -15.0),
        "Bay2_ADCS_Suite": (0.0, 0.0, 20.0),
        "Bay3_OBC_MassMemory": (0.0, 0.0, 60.0),
        "Bay4_EPS_BatteryPack": (0.0, 0.0, 95.0),
        "Bay5_COM_UHF_SBand": (0.0, 0.0, 130.0),
        "Bay6_GSE_Harness_Interface": (0.0, 0.0, 165.0),
        "ZenithEndPlate": (0.0, 0.0, 210.0),
        "DeployerRails_4x": (0.0, 0.0, 45.0),
    }

    exploded_meshes: Dict[str, Dict[str, object]] = {}
    export_objs = []

    for obj in assembled_doc.Objects:
        if not hasattr(obj, "Shape") or obj.Shape.isNull():
            continue
        name = obj.Name
        if name == "StowedDeployableSolarWings_2x":
            # Explode the two solar wings outward along -X and +X separately
            solids = obj.Shape.Solids
            for idx, solid in enumerate(solids):
                bb = solid.BoundBox
                dx = -135.0 if bb.Center.x < 0 else 135.0
                shifted = solid.copy()
                shifted.translate(App.Vector(dx, 0.0, 45.0))
                part_name = f"SolarWing_{'MinusX' if dx < 0 else 'PlusX'}"
                new_obj = exploded_doc.addObject("Part::Feature", part_name)
                new_obj.Shape = shifted
                export_objs.append(new_obj)
                exploded_meshes[part_name] = _tessellate_shape(shifted)
        else:
            dx, dy, dz = offsets.get(name, (0.0, 0.0, 0.0))
            shifted = obj.Shape.copy()
            shifted.translate(App.Vector(dx, dy, dz))
            new_obj = exploded_doc.addObject("Part::Feature", name)
            new_obj.Shape = shifted
            if name != "Nadir_30deg_Optical_FOV_Cone":
                export_objs.append(new_obj)
            exploded_meshes[name] = _tessellate_shape(shifted)

    exploded_doc.recompute()
    exploded_fcstd = cad_dir / "atmos3u_exploded_assembly.FCStd"
    exploded_step = cad_dir / "atmos3u_exploded_assembly.step"
    exploded_doc.saveAs(str(exploded_fcstd))
    Part.export(export_objs, str(exploded_step))

    mesh_bundle = {
        "assembled": assembled_meshes,
        "exploded": exploded_meshes,
    }
    mesh_json = cad_dir / "cad_meshes_temp.json"
    mesh_json.write_text(json.dumps(mesh_bundle), encoding="utf-8")
    return mesh_json


if __name__ in ("__main__", "export_exploded_and_meshes"):
    out = build_exploded_and_export_meshes(Path(__file__).resolve().parent)
    print(f"Exported exploded CAD and meshes to {out}")
