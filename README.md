# Scissor Production Line (with rubber grip)

Simulation of a steel scissor line with moulded rubber grips.

| Part | Made by | Notes |
|---|---|---|
| Upper blade | Forge | one piece, finger hole included |
| Lower blade | Forge | one piece, finger hole included |
| Pivot bolt | Turn | joins the two blades |
| Rubber grip | Mold | moulded grip for the finger holes (one part = the grip set) |

Flow: make -> QC -> bin -> assembly -> final QC -> packaging -> shipped.

- `python prod.py` console simulation
- `python hmi.py` operator panel with hardening furnace control
- `python anim.py` writes `scissor_production_line.gif`
- `cd CMMS && python cmms_init.py && python cmms_app.py` maintenance system

## Defect detection (`defect_detection/`)

Needs Python 3.12 or older (pinned PyTorch).

    cd defect_detection
    pip install -r requirements.txt
    python pipelines/train_pipeline.py   # optional: retrain (a model.pt is included in the zip)
    cd ..
    python hmi.py

Defect classes: ok, missing_bolt, rust_spot, bent_blade, broken_tip.

## Defect detection

Classes: ok, missing_bolt, rust_spot, bent_blade, broken_tip, missing_grip. The trained model is included (`defect_detection/artifacts/model.pt`).
Setup and run steps are the same as before: `pip install -r defect_detection/requirements.txt` and `pip install -r CMMS/requirements.txt`, then `python hmi.py` (Python 3.12 or older).
