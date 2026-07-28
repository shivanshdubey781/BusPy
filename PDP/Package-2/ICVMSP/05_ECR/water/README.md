# WTR-001 Water Demand Analytics Engine

## Purpose

Calculate and report water demand analytics, tank capacity, and pump flow requirements from the frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `water_calculations.json` (raw calculation values structured by equipment and building/department)
- `water_summary.json` (standardized summary structure with plant, building, validation, and EDQI metrics)
- `engine_metadata.json` (execution audit trail metadata)

## Generated Reports

- `Water_Load_Report.md`
- `Building_Water_Summary.md`
- `Water_Storage_Recommendation.md`
- `Pump_Recommendation.md`
- `Water_Calculation_Report.md`
- `Water_Validation_Report.md`

## Dependencies

- `core.analytics_base` (base engine framework)
- `core.engineering_constants` (shared water diversity factor)
- `core.engineering_units` (standardised engineering units)
- `core.engineering_logger` (centralised logging)

## Future Extensions

- Calculate water treatment plant (WTP/STP) requirements.
- Analyze daily variations and peak factor distributions.
