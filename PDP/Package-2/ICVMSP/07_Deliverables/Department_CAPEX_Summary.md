# Department CAPEX Summary

## Purpose

Department CAPEX Summary

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Investment is calculated as Equipment Cost x Quantity.
- Building investment allocates shared equipment equally across linked buildings.
- Investment density is calculated as Investment / Area.
- Building classification uses thresholds from engineering_constants.py: {'low_max': 10000000, 'medium_max': 25000000, 'high_max': 50000000}.
- Future replacement values remain NULL where no escalation basis exists.

## Engineering Assumptions

- Unknown values remain NULL.
- No CAPEX values are estimated.
- Cost unit is Indian Rupees.

## Results

| Department | Equipment Count | Investment | Avg Cost | Density (INR/sq.m) |
| --- | --- | --- | --- | --- |
| Painting | 7 | INR 18,800,000 | INR 2,685,714 | 29,759.55 |
| Utility - Electrical | 11 | INR 18,000,000 | INR 1,636,364 | 65,902.68 |
| Structural Fabrication | 10 | INR 10,300,000 | INR 1,030,000 | 54,347.83 |
| Material Handling | 6 | INR 8,940,000 | INR 1,490,000 | 274,907.75 |
| Utility - Fire Fighting | 8 | INR 7,220,000 | INR 902,500 | 54,347.01 |
| Body Assembly | 6 | INR 5,900,000 | INR 983,333 | 36,289.83 |
| Utility - Paint Shop | 3 | INR 5,900,000 | INR 1,966,667 | 127,018.3 |
| Utility - ETP/STP | 4 | INR 5,850,000 | INR 1,462,500 | 35,779.82 |
| Utility - Compressed Air | 4 | INR 5,450,000 | INR 1,362,500 | 225,579.47 |
| Inspection | 5 | INR 5,180,000 | INR 1,036,000 | 96,121.73 |
| Utility - Water | 4 | INR 4,800,000 | INR 1,200,000 | 27,193.93 |
| Utility - HVAC | 4 | INR 3,860,000 | INR 965,000 | 276,901 |
| Welding | 7 | INR 3,310,000 | INR 472,857 | 86,899.45 |
| Utility - IT Infrastructure | 7 | INR 2,800,000 | INR 400,000 | 430,107.53 |
| Final Assembly | 5 | INR 1,900,000 | INR 380,000 | 70,527.1 |
| Utility - Gas System | 4 | INR 1,300,000 | INR 325,000 | 36,827.2 |

## Building Summary

| Building | Equipment Count | Investment | Avg Cost | Most Expensive Equipment | Density (INR/sq.m) | Class |
| --- | --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 68 | INR 42,045,000 | INR 618,309 | HT Yard | 12,559.86 | High Investment |
| Rear Shed (C) | 77 | INR 67,465,000 | INR 876,169 | HT Yard | 9,236.97 | Critical Investment |

## Plant Summary

| Metric | Value |
| --- | --- |
| Total Equipment Investment | INR 109,510,000 |
| Average Equipment Cost | INR 1,152,737 |
| Highest Value Building | Rear Shed (C) |
| Highest Value Department | Painting |
| Average Investment per Equipment | INR 1,152,737 |
| Investment per sq.m | 10,281.31 |
| Current Replacement Value | INR 109,510,000 |
| Future Replacement Value | NULL |

## Validation Summary

| Check | Result | Details |
| --- | --- | --- |
| Missing Cost | PASS | 0 retained as NULL |
| Negative Cost | PASS | 0 |
| Duplicate Equipment | PASS | 0 |
| Missing Building | PASS | 0 |
| Missing Department | PASS | 0 |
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

- CAPEX outputs are generated from frozen PMDB baselines.
- Report structure has been standardized.

## Generated On

2026-07-20T14:58:43.892556+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
