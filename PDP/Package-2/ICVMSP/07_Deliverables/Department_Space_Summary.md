# Department Space Summary

## Purpose

Department Space Summary

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Department occupied area is aggregated by equipment category.
- Department area is allocated proportionally from occupied footprint within each building.

## Engineering Assumptions

- Area unit is `sq.m`.
- Missing footprint values remain NULL.
- Shared equipment is split equally across linked buildings.
- Utilization thresholds are read from `engineering_constants.py`.

## Results

| Department | Department Area (sq.m) | Occupied (sq.m) | Free (sq.m) | Utilization % | Equipment |
| --- | --- | --- | --- | --- | --- |
| Body Assembly | 1,026.14 | 209.03 | 817.1 | 20.37 | 6 |
| Final Assembly | 155.06 | 31.59 | 123.47 | 20.37 | 5 |
| Inspection | 264.52 | 53.88 | 210.63 | 20.37 | 5 |
| Material Handling | 472.87 | 97.55 | 375.32 | 20.63 | 6 |
| Painting | 3,101.21 | 631.74 | 2,469.47 | 20.37 | 7 |
| Structural Fabrication | 1,015.3 | 226.68 | 788.62 | 22.33 | 10 |
| Utility - Compressed Air | 178.79 | 38.09 | 140.7 | 21.3 | 4 |
| Utility - ETP/STP | 767.51 | 163.51 | 604 | 21.3 | 4 |
| Utility - Electrical | 1,282.09 | 273.13 | 1,008.95 | 21.3 | 11 |
| Utility - Fire Fighting | 623.6 | 132.85 | 490.75 | 21.3 | 8 |
| Utility - Gas System | 165.71 | 35.3 | 130.41 | 21.3 | 4 |
| Utility - HVAC | 130.83 | 27.87 | 102.95 | 21.3 | 4 |
| Utility - IT Infrastructure | 30.53 | 6.5 | 24.02 | 21.3 | 7 |
| Utility - Paint Shop | 226.03 | 46.45 | 179.58 | 20.55 | 3 |
| Utility - Water | 915.78 | 195.1 | 720.68 | 21.3 | 4 |
| Welding | 295.44 | 65.96 | 229.48 | 22.33 | 7 |

## Building Summary

| Building | Floor Area (sq.m) | Occupied (sq.m) | Free (sq.m) | Utilization % | Equipment | Class |
| --- | --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 3,347.57 | 747.4 | 2,600.17 | 22.33 | 68 | Under Utilized |
| Rear Shed (C) | 7,303.8 | 1,487.84 | 5,815.96 | 20.37 | 77 | Under Utilized |

## Plant Summary

| Metric | Value |
| --- | --- |
| Total Plant Area (sq.m) | 16,650 |
| Total Building Area (sq.m) | 10,651.37 |
| Occupied Area (sq.m) | 2,235.24 |
| Free Area (sq.m) | 8,416.13 |
| Overall Utilization % | 20.99 |
| Expansion Capacity % | 79.01 |
| Equipment Density / 1000 sq.m | 8.92 |

## Validation Summary

| Metric | Value |
| --- | --- |
| Equipment Count | 95 |
| Known Values | 75 |
| Missing Values | 20 |
| Invalid Values | 0 |
| Duplicate IDs | 0 |
| Warnings | 5 |
| Errors | 0 |
| PASS / FAIL | PASS |

## Engineering Data Quality

| Attribute | Known | Missing | Completeness % |
| --- | --- | --- | --- |
| Power Requirement | 57 | 38 | 60.0 |
| Air Requirement | 17 | 78 | 17.9 |
| Water Requirement | 13 | 82 | 13.7 |
| Footprint Area | 75 | 20 | 78.9 |
| Equipment Cost | 95 | 0 | 100.0 |
| Useful Life | 95 | 0 | 100.0 |
| Weight | 0 | 95 | 0.0 |
| Dimensions | 0 | 95 | 0.0 |
| Building Area | 2 | 0 | 100.0 |

## Remarks

- Department summaries are dashboard-ready analytical allocations.

## Generated On

2026-07-20T14:32:11.344889+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
