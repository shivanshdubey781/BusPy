# AIR-001 Compressed Air Load Engine

## Purpose

Calculate and report compressed-air connected and demand load analytics from the frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `air_calculations.json` (raw calculation values structured by equipment and building/department)
- `air_summary.json` (standardized summary structure with plant, building, validation, and EDQI metrics)
- `engine_metadata.json` (execution audit trail metadata)

## Generated Reports

- `Air_Load_Report.md`
- `Building_Air_Summary.md`
- `Compressor_Recommendation.md`
- `Air_Calculation_Report.md`
- `Air_Validation_Report.md`

## Dependencies

- `core.analytics_base` (base engine framework)
- `core.engineering_constants` (shared air simultaneity factor and standard compressor ratings)
- `core.engineering_units` (standardised engineering units)
- `core.engineering_logger` (centralised logging)

## Future Extensions

- Include compressed air piping pressure drop calculations.
- Support multiple compressor configuration scenarios.
