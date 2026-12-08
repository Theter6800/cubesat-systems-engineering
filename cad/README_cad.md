# Parametric FreeCAD 3U Assembly — ATMOS-3U

**CAD Generator Scripts:** [build_atmos3u_cad.py](build_atmos3u_cad.py) | [export_exploded_and_meshes.py](export_exploded_and_meshes.py) | [render_cad_views.py](render_cad_views.py)  
**Native FreeCAD Files:** [atmos3u_3u_assembly.FCStd](atmos3u_3u_assembly.FCStd) | [atmos3u_exploded_assembly.FCStd](atmos3u_exploded_assembly.FCStd)  
**Neutral STEP Exports:** [atmos3u_3u_assembly.step](atmos3u_3u_assembly.step) | [atmos3u_exploded_assembly.step](atmos3u_exploded_assembly.step)  
**Rendered Views:** [cad_assembled_view.png](../assets/cad_assembled_view.png) | [cad_exploded_view.png](../assets/cad_exploded_view.png)  
**Geometric Verification JSON:** [cad_geometry_verification.json](cad_geometry_verification.json)  

---

## Regenerating CAD Artifacts

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_atmos3u_cad.py
```

## Verified CAD Packaging Metrics (FreeCAD 1.1.1)

- **Deployer Rail Envelope:** `100.0 × 100.0 × 340.5 mm` (`SYS-001` / Cal Poly CDS Rev. 14.1)
- **Maximum Stowed Surface Protrusion (Solar Wings):** `4.5 mm` (`<= 6.5 mm` CDS Rev. 14.1 limit)
- **Minimum Internal Clearance to Deployer Wall:** `7.0 mm` (`>= 2.0 mm` `INT-001` requirement)
- **Minimum Inter-Bay Z Spacing:** `4.0 mm`
- **Nadir 30° Full-Cone Optical FOV Boolean Intersection:** `0.0 mm^3` (`PAY-003` unobstructed)
