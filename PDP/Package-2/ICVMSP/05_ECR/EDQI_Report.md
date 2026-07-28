# EDQI Report

## Purpose

Engineering Data Quality Index for the frozen MER-001 equipment register.

## Input Files

- `PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json`

## Calculation Method

- Known, missing, invalid, and text values are counted from the frozen equipment register.
- Completeness is calculated as `Known Values / Total Records x 100`.
- Quality Index is calculated as completeness reduced by the invalid-value share.

## Engineering Assumptions

- No engineering values are estimated.
- Missing attributes remain missing in the source register.

## Results

- Engine ID: `EDF-001`
- Architecture Version: `1.3.0`
- Architecture Status: `FROZEN`
- Processing Timestamp: `2026-07-20T15:11:54.090327+05:30`
- Source Register: `MER-001`
- Total Records: `95`
- Overall EDQI: `46.6`

## Building Summary

- Not applicable to EDQI.

## Plant Summary

- Not applicable to EDQI.

## Validation Summary

- Not applicable to EDQI.

## Engineering Data Quality

| Attribute | Known Values | Missing Values | Invalid Values | Text Values | Completeness % | Quality Index |
| --- | --- | --- | --- | --- | --- | --- |
| Power Requirement | 57 | 38 | 0 | 0 | 60.0 | 60.0 |
| Air Requirement | 17 | 78 | 4 | 17 | 17.9 | 13.7 |
| Water Requirement | 13 | 82 | 0 | 13 | 13.7 | 13.7 |
| Footprint Area | 75 | 20 | 0 | 0 | 78.9 | 78.9 |
| Equipment Cost | 95 | 0 | 0 | 0 | 100.0 | 100.0 |
| Useful Life | 95 | 0 | 0 | 0 | 100.0 | 100.0 |
| Installation Year | 0 | 95 | 0 | 0 | 0.0 | 0.0 |
| Weight | 0 | 95 | 0 | 0 | 0.0 | 0.0 |
| Dimensions | 0 | 95 | 0 | 0 | 0.0 | 0.0 |
| Building Area | 2 | 0 | 0 | 0 | 100.0 | 100.0 |

## Remarks

- This report reflects the frozen register state only.

## Generated On

2026-07-20T15:11:54.090327+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
