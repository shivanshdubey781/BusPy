# CEP Architecture Principles

Status: Accepted

Date: 2026-07-14

---

This document captures the enduring design philosophy of CEP.

## Principles

### Single Responsibility

Every module should have one clear purpose.

### Repository-Driven

Engineering data originates from the repository, not from renderers.

### Deterministic Outputs

The same inputs should always produce the same results.

### Backward Compatibility

Preserve compatibility throughout the 0.x series unless there is a compelling reason to break it.

### Layered Architecture

Higher layers orchestrate; lower layers implement specialized responsibilities.

### Configuration over Hardcoding

Policies belong in configuration objects such as DrawingStandard, not scattered through the code.

---

## Usage

Use these principles when evaluating new architecture, reviewing package proposals, or deciding whether a change belongs in CEP 1.x or should wait for CEP 2.x.
