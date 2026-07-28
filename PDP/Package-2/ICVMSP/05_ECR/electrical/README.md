# ELE-001 Electrical Load Engine

## Purpose

Calculate and report electrical connected and demand load analytics from the frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `electrical_calculations.json` (raw calculation values structured by equipment and building/department)
- `electrical_summary.json` (standardized summary structure with plant, building, validation, and EDQI metrics)
- `engine_metadata.json` (execution audit trail metadata)

## Generated Reports

- `Electrical_Load_Report.md`
- `Building_Load_Summary.md`
- `Transformer_Recommendation.md`
- `DG_Recommendation.md`
- `Electrical_Calculation_Report.md`
- `Electrical_Validation_Report.md`

## Dependencies

- `core.analytics_base` (base engine framework)
- `core.engineering_constants` (shared electrical diversity/power factors and ratings)
- `core.engineering_units` (standardised engineering units)
- `core.engineering_logger` (centralised logging)

## Future Extensions

- Support dynamic input selection for customized diversity factor scenarios.
- Implement motor efficiency tables to refine kVA calculations.
