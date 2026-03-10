# Development Notes

## Assumptions

- `.nwf` files are XML and may include varying node names depending on Nintex version and export style.
- Migration output is intended as engineering scaffold, not direct runtime parity.
- Action mappings are expected to evolve over time through config changes.

## Schema Uncertainty Notes

- Action containers can differ (`Actions`, `ActionCollection`, `Steps`, etc.).
- Attributes for type and names may vary (`Type`, `ActionType`, `Class`, `DisplayName`).
- Conditional and branch nodes can be represented differently across tenants and versions.

## Parser Enhancement Ideas

- Introduce parser plugins keyed by schema fingerprint.
- Capture additional provenance metadata (line numbers, XPath-like paths).
- Implement richer extraction for nested action payload data and expression trees.
- Add specialized support for approvals, task forms, and reusable workflow actions.

## Engineering Tradeoffs Chosen

- Dataclasses instead of heavier validation frameworks to keep onboarding and runtime simple.
- Heuristic parser with unsupported-item preservation to avoid silent data loss.
- Configuration-driven mapping to reduce code churn for new action mappings.
- Deterministic output file names to simplify automation and diffs.
