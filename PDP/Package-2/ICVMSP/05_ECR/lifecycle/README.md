# LIF-001 Asset Lifecycle Analytics Engine

## Purpose

Calculate asset lifecycle analytics, replacement priorities, risk index, and five-year replacement planning from frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `lifecycle_calculations.json`
- `lifecycle_summary.json`
- `engine_metadata.json`

## Generated Reports

- `Lifecycle_Report.md`
- `Building_Lifecycle_Summary.md`
- `Department_Lifecycle_Summary.md`
- `Replacement_Plan_Report.md`
- `Lifecycle_Risk_Report.md`
- `Lifecycle_Calculation_Report.md`
- `Lifecycle_Validation_Report.md`

## Dependencies

- `core.analytics_base`
- `core.engineering_constants`
- `core.engineering_logger`
- `core.validation`
- `core.edqi`
