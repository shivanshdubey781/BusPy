# Building Air Summary

## Purpose

Building Air Summary

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Building air totals are allocated from the frozen compressed-air calculation output.

## Engineering Assumptions

- Air unit is `CFM`.

## Results

| Building Name | Equipment Count | Connected Air (CFM) | Demand Air (CFM) | Compressor Allocation | Remarks |
| --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 68 | 25,993.11 | 22,094.14 | Future | Shared equipment allocated equally across linked buildings. |
| Rear Shed (C) | 77 | 48,516.22 | 41,238.79 | Future | Shared equipment allocated equally across linked buildings. |

## Building Summary

| Building Name | Equipment Count | Connected Air (CFM) | Demand Air (CFM) | Compressor Allocation | Remarks |
| --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 68 | 25,993.11 | 22,094.14 | Future | Shared equipment allocated equally across linked buildings. |
| Rear Shed (C) | 77 | 48,516.22 | 41,238.79 | Future | Shared equipment allocated equally across linked buildings. |

## Plant Summary

| Metric | Value |
| --- | --- |
| Total Equipment | 95 |
| Connected Air (CFM) | 74,509.33 |
| Demand Air (CFM) | 63,332.93 |
| Recommended Compressor (CFM) | 75000 |
| Largest Consumer Building | Rear Shed (C) |

## Validation Summary

| Metric | Value |
| --- | --- |
| Equipment Count | 95 |
| Known Values | 13 |
| Missing Values | 82 |
| Invalid Values | 4 |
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

## Remarks

- Air outputs are frozen and numerically unchanged.
- Report structure has been standardized.

## Generated On

2026-07-20T14:31:46.748423+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
