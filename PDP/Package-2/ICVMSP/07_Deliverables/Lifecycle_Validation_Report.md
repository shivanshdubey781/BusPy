# Lifecycle Validation Report

## Purpose

Lifecycle Validation Report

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

| Check | Result | Details |
| --- | --- | --- |
| Missing Useful Life | PASS | 0 |
| Missing Installation Year | PASS | 95 retained as NULL |
| Negative Useful Life | PASS | 0 |
| Duplicate Equipment | PASS | 0 |
| Missing Cost | PASS | 0 retained as NULL |
| Overall Validation | PASS | Frozen data sources respected |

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

2026-07-20T15:11:54.122242+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
