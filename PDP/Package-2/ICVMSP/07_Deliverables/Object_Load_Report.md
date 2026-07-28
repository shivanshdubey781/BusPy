# Object Load Report

## Objective

Verify that the annotated engineering objects from `MSL-001.annotations.json` were loaded into the Digital Factory Model.

## Inputs

- `01_Master_Inputs/Drawings/Plant_layout.jpeg`
- `01_Master_Inputs/Drawings/MSL-001.annotations.json`

## Result

- Annotation objects loaded: 14
- Digital Factory Model objects: 14
- Missing annotated objects: 0

## Loaded Objects

| Object ID | Object Type | Status |
| --- | --- | --- |
| PLT-001 | Plot Boundary | Loaded |
| BLD-001 | Fabrication Shop | Loaded |
| BLD-002 | Rear Shed | Loaded |
| ROA-001 | Road | Loaded |
| GAT-001 | Gate | Loaded |
| GAT-002 | Gate | Loaded |
| PRK-001 | Parking | Loaded |
| PRK-002 | Parking | Loaded |
| PRK-003 | Parking | Loaded |
| GRN-001 | Green Area | Loaded |
| UTL-001 | Utility Corridor | Loaded |
| LBL-001 | Label | Loaded |
| LBL-002 | Label | Loaded |
| LBL-003 | Label | Loaded |

## Notes

- The model was populated without OCR.
- Geometry was driven by configurable annotations.
- The original uploaded drawing was preserved unchanged.
