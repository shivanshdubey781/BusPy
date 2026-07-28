# Executive KPI Report

## Purpose

Executive KPI Report

## Input Files

- 05_ECR/electrical/electrical_summary.json
- 05_ECR/air/air_summary.json
- 05_ECR/water/water_summary.json
- 05_ECR/space/space_summary.json
- 05_ECR/capex/capex_summary.json
- 05_ECR/lifecycle/lifecycle_summary.json

## Calculation Method

- Consumes existing analytics summary JSON outputs only.
- Does not read PMDB equipment records for engineering calculations.
- Management indexes and health scores are derived from published summary metrics.

## Engineering Assumptions

- Architecture version must match the frozen analytics baseline.
- Missing upstream KPI values remain NULL or neutral in score-only indexes.

## Results

| Section | KPI | Value |
| --- | --- | --- |
| utilities | electrical_connected_load_kw | 980.2 |
| utilities | electrical_demand_kw | 784.16 |
| utilities | air_demand_cfm | 63,332.93 |
| utilities | water_demand_lpd | 6,118,950 |
| space | space_utilization_percent | 20.99 |
| space | expansion_capacity_percent | 79.01 |
| space | equipment_density_per_1000_sq_m | 8.92 |
| finance | total_investment_inr | 109,510,000 |
| finance | investment_density_inr_per_sq_m | 10,281.31 |
| finance | replacement_value_inr | 109,510,000 |
| lifecycle | critical_assets | 0 |
| lifecycle | lifecycle_risk | Low |
| lifecycle | remaining_useful_life_years |  |
| data_quality | overall_edqi_percent | 45.8 |
| data_quality | power_completeness_percent | 60 |
| data_quality | air_completeness_percent | 17.9 |
| data_quality | water_completeness_percent | 13.7 |
| data_quality | footprint_completeness_percent | 78.9 |
| data_quality | installation_year_completeness_percent |  |
| composite | power_density_kw_per_sq_m | 0.09 |
| composite | investment_density_inr_per_sq_m | 10,281.31 |
| composite | utility_intensity_index | 2,061,022.36 |
| composite | expansion_readiness_index | 79.01 |
| composite | lifecycle_readiness_index | 100 |
| composite | engineering_data_quality_index | 45.8 |
| composite | factory_readiness_score | 80 |
| composite | factory_health_score | 84.96 |

## Plant Summary

| Metric | Value |
| --- | --- |
| factory_health_score | 84.96 |
| factory_readiness_score | 80 |
| engineering_data_quality_index | 45.8 |
| lifecycle_readiness_index | 100 |
| expansion_readiness_index | 79.01 |

## Building Summary

| Building | Investment | Utilization % | Electrical kW | Air CFM | Water LPD | Lifecycle | Score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | INR 42,045,000 | 22.33 | 392.96 | 22,094.14 | 3,056,475 | Healthy/Unknown | 47.33 |
| Rear Shed (C) | INR 67,465,000 | 20.37 | 391.2 | 41,238.79 | 3,062,475 | Healthy/Unknown | 45.37 |

## Department Summary

| Department | Investment | Utilization % | Equipment Count | Lifecycle Risk | Score |
| --- | --- | --- | --- | --- | --- |
| Body Assembly | INR 5,900,000 | 20.37 | 6 | Low/Unknown | 45.37 |
| Final Assembly | INR 1,900,000 | 20.37 | 5 | Low/Unknown | 45.37 |
| Inspection | INR 5,180,000 | 20.37 | 5 | Low/Unknown | 45.37 |
| Material Handling | INR 8,940,000 | 20.63 | 6 | Low/Unknown | 45.63 |
| Painting | INR 18,800,000 | 20.37 | 7 | Low/Unknown | 45.37 |
| Structural Fabrication | INR 10,300,000 | 22.33 | 10 | Low/Unknown | 47.33 |
| Utility - Compressed Air | INR 5,450,000 | 21.3 | 4 | Low/Unknown | 46.3 |
| Utility - ETP/STP | INR 5,850,000 | 21.3 | 4 | Low/Unknown | 46.3 |
| Utility - Electrical | INR 18,000,000 | 21.3 | 11 | Low/Unknown | 46.3 |
| Utility - Fire Fighting | INR 7,220,000 | 21.3 | 8 | Low/Unknown | 46.3 |
| Utility - Gas System | INR 1,300,000 | 21.3 | 4 | Low/Unknown | 46.3 |
| Utility - HVAC | INR 3,860,000 | 21.3 | 4 | Low/Unknown | 46.3 |
| Utility - IT Infrastructure | INR 2,800,000 | 21.3 | 7 | Low/Unknown | 46.3 |
| Utility - Paint Shop | INR 5,900,000 | 20.55 | 3 | Low/Unknown | 45.55 |
| Utility - Water | INR 4,800,000 | 21.3 | 4 | Low/Unknown | 46.3 |
| Welding | INR 3,310,000 | 22.33 | 7 | Low/Unknown | 47.33 |

## Validation Summary

| Check | Result | Details |
| --- | --- | --- |
| Missing Summary Files | PASS | None |
| Invalid JSON | PASS | None |
| Architecture Version Match | PASS | 1.3.0 |
| Engine Version | PASS | Rev-00 |
| Metadata Integrity | PASS | OK |
| Overall Validation | PASS | Summary-consumer checks complete |

## Remarks

- KPI-001 consumed existing analytics outputs only.
- No PMDB engineering calculations were duplicated.
- Architecture remains frozen.

## Generated On

2026-07-20T15:26:55.745127+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
