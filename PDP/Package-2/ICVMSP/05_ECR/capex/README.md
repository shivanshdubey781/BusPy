# CAP-001 Capital Expenditure Analytics Engine

## Purpose

Calculate and report capital expenditure analytics from the frozen Package-2 engineering baselines.

## Inputs

- `PDP/Package-2/ICVMSP/04_PMDB/site_master.json`
- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`
- `PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json`

## Outputs

- `capex_calculations.json`
- `capex_summary.json`
- `engine_metadata.json`

## Generated Reports

- `CAPEX_Report.md`
- `Building_CAPEX_Summary.md`
- `Department_CAPEX_Summary.md`
- `Replacement_Value_Report.md`
- `CAPEX_Validation_Report.md`
- `CAPEX_Calculation_Report.md`

## Dependencies

- `core.analytics_base`
- `core.engineering_constants`
- `core.engineering_logger`
- `core.validation`
- `core.edqi`
