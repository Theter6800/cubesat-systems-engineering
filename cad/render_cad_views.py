"""Render high-resolution assembled and exploded FreeCAD views to assets/*.png.

Uses exact OpenCASCADE tessellated faces and feature edges exported from
FreeCAD (.FCStd) via cad/export_exploded_and_meshes.py.
Run with system Python (matplotlib):
    /usr/bin/python3 cad/render_cad_views.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

PART_STYLES: Dict[str, Tuple[str, float, str]] = {
    "DeployerRails_4x": ("#cfd8dc", 0.85, "4x Al 7075-T6 Corner Rails"),
    "NadirEndPlate_Aperture": ("#607d8b", 0.95, "Nadir Plate + Optical Aperture"),
    "ZenithEndPlate": ("#607d8b", 0.95, "Zenith End Plate"),
    "StowedDeployableSolarWings_2x": ("#1d4ed8", 0.72, "Dual 3U Stowed Solar Wings"),
    "SolarWing_MinusX": ("#1d4ed8", 0.90, "Solar Wing (-X)"),
    "SolarWing_PlusX": ("#1d4ed8", 0.90, "Solar Wing (+X)"),
    "Bay1_Payload_NMTR_SES": ("#ef5350", 0.94, "Bay 1: Payload (NMTR-SES)"),
    "Bay2_ADCS_Suite": ("#ab47bc", 0.94, "Bay 2: 3-Axis ADCS Suite"),
    "Bay3_OBC_MassMemory": ("#26a69a", 0.94, "Bay 3: OBC + 4 GB NVM"),
    "Bay4_EPS_BatteryPack": ("#ffa726", 0.94, "Bay 4: EPS + 45 Wh Battery"),
    "Bay5_COM_UHF_SBand": ("#29b6f6", 0.94, "Bay 5: UHF + S-Band Comms"),
    "Bay6_GSE_Harness_Interface": ("#8d6e63", 0.94, "Bay 6: GSE & Harness Interface"),
    "Nadir_30deg_Optical_FOV_Cone": ("#fbbf24", 0.22, "30° Nadir Optical FOV Cone"),
}


def _render_scene(
    meshes: Dict[str, Dict[str, object]],
    title: str,
    subtitle: str,
    out_png: Path,
    elev: float,
    azim: float,
    is_exploded: bool = False,
) -> None:
    fig = plt.figure(figsize=(14, 9.0), dpi=180, facecolor="#ffffff")
    ax = fig.add_subplot(111, projection="3d", facecolor="#f8fafc")

    all_pts = []
    for name, mesh in meshes.items():
        verts = np.array(mesh["vertices"], dtype=float)
        tris = np.array(mesh["triangles"], dtype=int)
        if len(verts) == 0 or len(tris) == 0:
            continue
        all_pts.append(verts)
        poly_verts = verts[tris]
        color, alpha, _ = PART_STYLES.get(name, ("#90a4ae", 0.85, name))
        edge_col = "#37474f" if "Cone" not in name else "#d97706"
        lw = 0.25 if "Cone" not in name else 0.15

        coll = Poly3DCollection(
            poly_verts,
            facecolors=color,
            edgecolors=edge_col,
            linewidths=lw,
            alpha=alpha,
            shade=True,
        )
        ax.add_collection3d(coll)

        if "Cone" not in name:
            for edge_pts in mesh["edges"]:
                ep = np.array(edge_pts, dtype=float)
                ax.plot(ep[:, 0], ep[:, 1], ep[:, 2], color="#1e293b", linewidth=0.65, alpha=0.82)

    pts = np.vstack(all_pts)
    x_min, y_min, z_min = pts.min(axis=0)
    x_max, y_max, z_max = pts.max(axis=0)

    if is_exploded:
        ax.set_xlim(-240, 240)
        ax.set_ylim(-200, 200)
        ax.set_zlim(z_min - 20, z_max + 25)
        ax.set_box_aspect((1.0, 0.9, 1.55))
    else:
        ax.set_xlim(-120, 120)
        ax.set_ylim(-120, 120)
        ax.set_zlim(z_min - 15, z_max + 20)
        ax.set_box_aspect((1.0, 1.0, 1.95))

    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=9, labelpad=8)
    ax.set_ylabel("Y (mm)", fontsize=9, labelpad=8)
    ax.set_zlabel("Z Along Deployer Axis (mm)", fontsize=9, labelpad=10)
    ax.tick_params(labelsize=8)

    # Render clean projected 2D callouts with leader lines for exploded view
    fig.canvas.draw()
    if is_exploded:
        callouts: List[Tuple[float, float, float, float, float, str]] = [
            # (x3d, y3d, z3d, dx_pts, dy_pts, label)
            (0.0, 0.0, 543.0, 105, 8, "Zenith End Plate"),
            (0.0, 0.0, 485.0, 105, 4, "Bay 6: GSE & Harness"),
            (0.0, 0.0, 416.0, 105, 0, "Bay 5: UHF + S-Band Comms"),
            (0.0, 0.0, 326.0, 105, -2, "Bay 4: EPS + 45 Wh Battery"),
            (0.0, 0.0, 248.0, 105, -4, "Bay 3: OBC + 4 GB NVM"),
            (0.0, 0.0, 162.0, 105, -6, "Bay 2: 3-Axis ADCS Suite"),
            (0.0, 0.0, 44.0, 105, -6, "Bay 1: Payload (NMTR-SES)"),
            (0.0, 0.0, -49.0, 105, -6, "Nadir Aperture Plate"),
            (0.0, 0.0, -140.0, 105, -8, "30° Nadir FOV Cone (0.0 mm³ intrusion)"),
            (187.5, 0.0, 215.0, -130, 35, "Deployable Solar Wing (+X)"),
            (-187.5, 0.0, 215.0, 125, -40, "Deployable Solar Wing (-X)"),
        ]
        for x3, y3, z3, dx, dy, text in callouts:
            x2, y2, _ = proj3d.proj_transform(x3, y3, z3, ax.get_proj())
            ha = "left" if dx >= 0 else "right"
            ax.annotate(
                text,
                xy=(x2, y2),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha,
                va="center",
                fontsize=8.0,
                fontweight="bold",
                color="#0f172a",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#94a3b8", alpha=0.95),
                arrowprops=dict(arrowstyle="-|>", color="#475569", lw=0.9, shrinkA=0, shrinkB=2),
            )

    legend_handles = []
    for name in meshes:
        if name in PART_STYLES:
            col, alp, label = PART_STYLES[name]
            legend_handles.append(Patch(facecolor=col, edgecolor="#1e293b", alpha=min(1.0, alp + 0.15), label=label))
    ax.legend(
        handles=legend_handles,
        loc="upper left",
        bbox_to_anchor=(0.01, 0.96),
        fontsize=8.0,
        frameon=True,
        facecolor="white",
        edgecolor="#cbd5e1",
    )

    fig.suptitle(title, fontsize=14, fontweight="bold", color="#0f172a", y=0.97)
    ax.set_title(subtitle, fontsize=9.5, color="#475569", pad=10)
    plt.tight_layout(rect=[0.02, 0.01, 0.98, 0.93])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    mesh_file = repo_root / "cad" / "cad_meshes_temp.json"
    bundle = json.loads(mesh_file.read_text(encoding="utf-8"))

    _render_scene(
        bundle["assembled"],
        title="ATMOS-3U FreeCAD 3U CubeSat Assembly (Assembled Isometric View)",
        subtitle="Cal Poly CDS Rev. 14.1 Envelope: 100.0 × 100.0 × 340.5 mm | Stowed Wing Protrusion: 4.5 mm (<= 6.5 mm) | 30° Nadir FOV Clear",
        out_png=repo_root / "assets" / "cad_assembled_view.png",
        elev=18,
        azim=36,
        is_exploded=False,
    )
    _render_scene(
        bundle["exploded"],
        title="ATMOS-3U FreeCAD 3U CubeSat Exploded Structural & Subsystem Stack View",
        subtitle="6-Bay Internal Packaging (86 × 86 mm, 7.0 mm Wall Clearance) | 4x Corner Deployer Rails | Dual Hinged 3U Solar Wings",
        out_png=repo_root / "assets" / "cad_exploded_view.png",
        elev=16,
        azim=32,
        is_exploded=True,
    )
    print("Rendered updated assets/cad_assembled_view.png and assets/cad_exploded_view.png")


if __name__ == "__main__":
    main()
