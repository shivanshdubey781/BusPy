# Space Calculation Report

## Purpose

Space Calculation Report

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Occupied area is calculated as Quantity x Footprint Area.
- Source footprint in sq.ft is converted to sq.m using the frozen conversion constant.
- Building utilization is Occupied Area / Total Floor Area x 100.
- Expansion capacity is Free Area / Total Building Area x 100.

## Engineering Assumptions

- Area unit is `sq.m`.
- Missing footprint values remain NULL.
- Shared equipment is split equally across linked buildings.
- Utilization thresholds are read from `engineering_constants.py`.

## Results

| Equipment | Department | Quantity | Footprint / Unit (sq.m) | Occupied (sq.m) | Status |
| --- | --- | --- | --- | --- | --- |
| CNC Plasma Cutting Machine | Structural Fabrication | 2 | 37.16 | 74.32 | CALCULATED |
| Fiber Laser Cutting Machine (optional) | Structural Fabrication | 1 | 46.45 | 46.45 | CALCULATED |
| Hydraulic Shearing Machine | Structural Fabrication | 1 | 18.58 | 18.58 | CALCULATED |
| CNC Press Brake | Structural Fabrication | 1 | 23.23 | 23.23 | CALCULATED |
| Plate Rolling Machine | Structural Fabrication | 1 | 18.58 | 18.58 | CALCULATED |
| Pipe Bending Machine | Structural Fabrication | 1 | 13.94 | 13.94 | CALCULATED |
| Tube Cutting Machine | Structural Fabrication | 1 | 9.29 | 9.29 | CALCULATED |
| Section Cutting Saw | Structural Fabrication | 1 | 7.43 | 7.43 | CALCULATED |
| Iron Worker Machine | Structural Fabrication | 1 | 9.29 | 9.29 | CALCULATED |
| Drill Machine | Structural Fabrication | 1 | 5.57 | 5.57 | CALCULATED |
| MIG Welding Machine | Welding | 4 | 3.72 | 14.86 | CALCULATED |
| TIG Welding Machine | Welding | 2 | 3.72 | 7.43 | CALCULATED |
| Spot Welding Machine | Welding | 2 | 5.57 | 11.15 | CALCULATED |
| Stud Welding Machine | Welding | 1 | 2.79 | 2.79 | CALCULATED |
| Welding Positioner | Welding | 1 | 5.57 | 5.57 | CALCULATED |
| Welding Rotator | Welding | 1 | 9.29 | 9.29 | CALCULATED |
| Welding Fume Extraction Units | Welding | 2 | 7.43 | 14.86 | CALCULATED |
| Assembly Fixtures (set) | Body Assembly | 1 | 46.45 | 46.45 | CALCULATED |
| Chassis Alignment Jig | Body Assembly | 1 | 27.87 | 27.87 | CALCULATED |
| Roof Assembly Jig | Body Assembly | 1 | 23.23 | 23.23 | CALCULATED |
| Side Panel Fixture | Body Assembly | 2 | 18.58 | 37.16 | CALCULATED |
| Floor Assembly Fixture | Body Assembly | 1 | 18.58 | 18.58 | CALCULATED |
| Lifting Gantries | Body Assembly | 2 | 27.87 | 55.74 | CALCULATED |
| Pretreatment Tank (7-stage) | Painting | 1 | 139.35 | 139.35 | CALCULATED |
| Dip Painting Tank (E-coat) | Painting | 1 | 111.48 | 111.48 | CALCULATED |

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

- The equipment table shows the first 25 records; full calculations are in `space_calculations.json`.

## Generated On

2026-07-20T14:32:11.344889+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
