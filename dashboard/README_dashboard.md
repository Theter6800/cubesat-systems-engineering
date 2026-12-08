# ATMOS-3U Interactive Portfolio Dashboard

**Application Entry Point:** [app.py](app.py)  

## Launch Instructions

```bash
cd /Users/anirudh/cubesat-systems-engineering
source .venv/bin/activate
streamlit run dashboard/app.py
```

## Dashboard Sections

1. **Requirements & RTM:** Interactive subsystem/verification-method filters and stacked coverage visualization across all 38 requirements.
2. **Architecture & Trade Studies:** Ranked weighted scores across `TRD-EPS-01`, `TRD-ADCS-01`, `TRD-COM-01`, and `TRD-STR-01`.
3. **CAD Packaging & Budgets:** FreeCAD 3U Z-axis bay stack + CG visualization, mass breakdown, power mode loads, transient hot/cold thermal limits, and RF/data margins.
4. **Risk, FMEA & AIV Plan:** Pre- vs. post-mitigation risk score reduction, FMEA RPN ranking, and the 38-row Verification Control Matrix (VCD).
