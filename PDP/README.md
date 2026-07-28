# Project Delivery Program (PDP)

This repository is the foundation for the Project Delivery Program and is independent of the CEP software repository.

Package-1 establishes the repository structure, governance framework, numbering rules, release management framework, and empty templates only. No engineering content is created in this phase.

## Purpose

Provide a modular, repository-driven, markdown-first, version-controlled foundation that is ready for Word or PDF export.

## Scope

This package includes:

- Repository structure
- Folder hierarchy
- README files
- Governance templates
- Numbering standards
- Release management framework

This package excludes:

- Engineering content
- PMDB content
- DPR content
- Engineering Knowledge Base articles
- Master Data Registers

## Repository Layout

```text
PDP/
|-- README.md
|-- docs/
|   |-- README.md
|   |-- PMDB/
|   |-- CES/
|   |-- EKB/
|   |-- KM/
|   |-- DPR/
|   |-- Engineering/
|   |-- Financial/
|   |-- Compliance/
|   |-- Procurement/
|   |-- Presentations/
|   |-- Releases/
|   `-- Templates/
|-- drawings/
|-- calculations/
|-- boq/
|-- vendors/
|-- schedules/
|-- risks/
|-- approvals/
`-- archive/
```

## Numbering Standard

Document numbering is reserved for future use and follows this convention:

| Prefix | Example |
| --- | --- |
| PMDB | PMDB-001 |
| MDR | MDR-001 |
| PES | PES-001 |
| PADR | PADR-001 |
| CAL | CAL-001 |
| GA | GA-001 |
| BOQ | BOQ-001 |
| VEN | VEN-001 |
| RSK | RSK-001 |
| SCH | SCH-001 |
| REL | REL-001 |

## Delivery Sequence

1. Package-1: Repository Foundation
2. Package-2: CES-001 Engineering Standards
3. Package-3: EKB-001 Engineering Knowledge Base
4. Package-4: KM-01 Knowledge Migration
5. Package-5: PMDB Repository Generation
6. Package-6: Project Delivery
