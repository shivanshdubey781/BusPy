# Electrical Load Report

## Purpose

Electrical Load Report

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Connected load is calculated as Quantity x Power Requirement.
- Demand load uses the frozen electrical diversity factor of 0.8.
- Transformer sizing uses the frozen power factor of 0.9.
- DG sizing uses the frozen power factor of 0.8.

## Engineering Assumptions

- Power unit is `kW`.
- Unknown power values remain NULL.
- Shared equipment is split equally across linked buildings.

## Results

| Metric | Value |
| --- | --- |
| Connected Load (kW) | 980.2 |
| Demand Load (kW) | 784.16 |
| Recommended Transformer (kVA) | 1000 |
| Recommended DG (kVA) | 1000 |

## Building Summary

| Building Name | Equipment Count | Connected Load (kW) | Demand Load (kW) | Transformer Allocation | Remarks |
| --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 68 | 491.2 | 392.96 | Future | Shared equipment allocated equally across linked buildings. |
| Rear Shed (C) | 77 | 489 | 391.2 | Future | Shared equipment allocated equally across linked buildings. |

## Plant Summary

| Metric | Value |
| --- | --- |
| Total Equipment | 95 |
| Connected Load (kW) | 980.2 |
| Demand Load (kW) | 784.16 |
| Required Transformer (kVA) | 871.29 |
| Recommended Transformer (kVA) | 1000 |
| Required DG (kVA) | 980.2 |
| Recommended DG (kVA) | 1000 |
| Largest Consumer Building | Phase-1 Front Shed (B) |

## Validation Summary

| Metric | Value |
| --- | --- |
| Equipment Count | 95 |
| Known Values | 57 |
| Missing Values | 38 |
| Invalid Values | 0 |
| Duplicate IDs | 0 |
| Warnings | 2 |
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

- Electrical outputs are frozen and numerically unchanged.
- Report structure has been standardized.

## Generated On

2026-07-20T14:31:46.800285+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
