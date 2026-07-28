# KPI-001 Unified Engineering KPI Engine

## Purpose

Consume existing analytics summaries and generate management KPIs, engineering scorecards, and executive dashboard datasets.

## Inputs

- `05_ECR/electrical/electrical_summary.json`
- `05_ECR/air/air_summary.json`
- `05_ECR/water/water_summary.json`
- `05_ECR/space/space_summary.json`
- `05_ECR/capex/capex_summary.json`
- `05_ECR/lifecycle/lifecycle_summary.json`

## Outputs

- `engineering_kpi.json`
- `engineering_scorecard.json`
- `dashboard_dataset.json`
- `engine_metadata.json`

## Rule

KPI-001 does not recalculate upstream electrical, air, water, space, CAPEX, or lifecycle engineering analytics.
