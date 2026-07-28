# Water Load Report

## Purpose

Water Load Report

## Input Files

- PDP/Package-2/ICVMSP/04_PMDB/site_master.json
- PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json
- PDP/Package-2/ICVMSP/08_Exports/Digital_Factory_Model.json

## Calculation Method

- Connected water demand is calculated from Quantity x Normalized Water Requirement.
- KLD and KL storage values are normalized to liters per day.
- LPH and LPM values are normalized using fixed engineering conversions.
- Peak water demand uses the frozen diversity factor of 0.75.

## Engineering Assumptions

- Water unit is `LPM` for flow metrics.
- Unknown or missing water values remain NULL.
- One-day storage is based on connected water demand.

## Results

| Metric | Value |
| --- | --- |
| Connected Water (L/day) | 8,158,600 |
| Peak Water (L/day) | 6,118,950 |
| One Day Storage (L) | 8,158,600 |
| Transfer Pump Flow (LPM) | 4,249.27 |
| Pressure Pump Flow (LPM) | 4,249.27 |

## Building Summary

| Building Name | Equipment Count | Connected Water (L/day) | Peak Water (L/day) | Water Allocation | Remarks |
| --- | --- | --- | --- | --- | --- |
| Phase-1 Front Shed (B) | 68 | 4,075,300 | 3,056,475 | Future | Shared water equipment is allocated equally across linked buildings. |
| Rear Shed (C) | 77 | 4,083,300 | 3,062,475 | Future | Shared water equipment is allocated equally across linked buildings. |

## Plant Summary

| Metric | Value |
| --- | --- |
| Total Equipment | 95 |
| Connected Water (L/day) | 8,158,600 |
| Peak Water (L/day) | 6,118,950 |
| Recommended Underground Tank (L) | 8,158,600 |
| Recommended Overhead Tank | NULL |
| Largest Consumer Building | Rear Shed (C) |

## Validation Summary

| Metric | Value |
| --- | --- |
| Equipment Count | 95 |
| Known Values | 13 |
| Missing Values | 82 |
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

- Water outputs are frozen and numerically unchanged.
- Report structure has been standardized.

## Generated On

2026-07-20T14:32:11.174345+05:30

## Engine Version

Rev-00

## Architecture Version

1.3.0
