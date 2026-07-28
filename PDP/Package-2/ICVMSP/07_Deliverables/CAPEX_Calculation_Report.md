# CAPEX Calculation Report

## Purpose

CAPEX Calculation Report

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
