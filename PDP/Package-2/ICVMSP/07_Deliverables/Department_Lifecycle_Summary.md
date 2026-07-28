# Department Lifecycle Summary

## Purpose

Department Lifecycle Summary

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Asset Age = Current Year - Installation Year.
- Remaining Useful Life = Useful Life - Asset Age.
- Replacement % = Asset Age / Useful Life x 100.
- Replacement priority and risk thresholds are read from engineering_constants.py.

## Engineering Assumptions

- Installation year is not estimated.
- Unknown age and remaining life values remain NULL.
- Five-year replacement plan skips assets with unavailable age.

## Results

| Department | Avg Age | Avg Remaining Life | Critical Count | Replacement Value |
| --- | --- | --- | --- | --- |
| Painting | NULL | NULL | 0 | INR 18,800,000 |
| Utility - Electrical | NULL | NULL | 0 | INR 18,000,000 |
| Structural Fabrication | NULL | NULL | 0 | INR 10,300,000 |
| Material Handling | NULL | NULL | 0 | INR 8,940,000 |
| Utility - Fire Fighting | NULL | NULL | 0 | INR 7,220,000 |
| Body Assembly | NULL | NULL | 0 | INR 5,900,000 |
| Utility - Paint Shop | NULL | NULL | 0 | INR 5,900,000 |
| Utility - ETP/STP | NULL | NULL | 0 | INR 5,850,000 |
| Utility - Compressed Air | NULL | NULL | 0 | INR 5,450,000 |
| Inspection | NULL | NULL | 0 | INR 5,180,000 |
| Utility - Water | NULL | NULL | 0 | INR 4,800,000 |
| Utility - HVAC | NULL | NULL | 0 | INR 3,860,000 |
| Welding | NULL | NULL | 0 | INR 3,310,000 |
| Utility - IT Infrastructure | NULL | NULL | 0 | INR 2,800,000 |
| Final Assembly | NULL | NULL | 0 | INR 1,900,000 |
| Utility - Gas System | NULL | NULL | 0 | INR 1,300,000 |

## Building Summary

| Building | Avg Age | Avg Remaining Life | Replacement Value Due | Critical Assets | Healthy Assets |
| --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | NULL | NULL | INR 42,045,000 | 0 | 0 |
| Rear Shed (C) | NULL | NULL | INR 67,465,000 | 0 | 0 |

## Plant Summary

| Metric | Value |
| --- | --- |
| Average Asset Age | NULL |
| Remaining Plant Life | NULL |
| Total Replacement Value | INR 109,510,000 |
| Critical Asset Count | 0 |
| Lifecycle Risk Index | Low |
| Lifecycle Distribution | {'Unknown': 95} |

## Validation Summary

| Check | Result | Details |
| --- | --- | --- |
| Missing Useful Life | PASS | 0 |
| Missing Installation Year | PASS | 95 retained as NULL |
| Negative Useful Life | PASS | 0 |
| Duplicate Equipment | PASS | 0 |
| Missing Cost | PASS | 0 retained as NULL |
| Overall Validation | PASS | Frozen data sources respected |

## Engineering Data Quality

| Attribute | Known | Missing | Completeness % |
| --- | --- | --- | --- |
| Power Requirement | 57 | 38 | 60.0 |
| Air Requirement | 17 | 78 | 17.9 |
| Water Requirement | 13 | 82 | 13.7 |
| Footprint Area | 75 | 20 | 78.9 |
| Equipment Cost | 95 | 0 | 100.0 |
| Useful Life | 95 | 0 | 100.0 |
| Installation Year | 0 | 95 | 0.0 |
| Weight | 0 | 95 | 0.0 |
| Dimensions | 0 | 95 | 0.0 |
| Building Area | 2 | 0 | 100.0 |

## Remarks

- Lifecycle outputs follow Analytics Standard v1.0 layout.
- Architecture remains frozen.

## Generated On

2026-07-20T15:11:54.116255+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
