# Usage With Codex 5.3

This document is a handoff guide for another coding model continuing implementation.

## Project Intent

Build a practical migration accelerator from Nintex `.nwf` to Power Automate scaffold artifacts with auditable intermediate outputs.

## Current Architecture

- `parser/`: XML load + schema-resilient parsing.
- `mapper/`: config-driven action mapping.
- `generator/`: intermediate JSON, report, scaffold flow JSON.
- `pipeline/`: orchestration across all layers.
- `packaging/`: ZIP bundling.

## Safe Extension Points

- Add action mappings in `mapper/action_map.json`.
- Expand parser node heuristics in `parser/nwf_parser.py`.
- Implement expression translators in generator layer and attach outputs to action inputs.
- Add richer report diagnostics in `generator/report_generator.py`.

## Coding Conventions

- Python 3.11+
- Type hints required
- Dataclasses for shared model contracts
- Structured logging for each pipeline stage
- Preserve unknown constructs instead of dropping data
- Deterministic file names and UTF-8 JSON output

## Priority Backlog

1. Expression translation support for Nintex formulas and lookups.
2. Better action parameter extraction for nested payload nodes.
3. Configurable connector reference templates by target environment.
4. Optional markdown-only migration plan export.
5. More real-world fixture files and parser regression tests.

## How Not To Break The Existing Pipeline

- Keep existing model fields backward compatible.
- Do not remove unsupported-item capture.
- Maintain output artifact names expected by tests and downstream automation.
- Keep `ConvertPipeline.run()` return fields stable.
- Preserve `--report-only` behavior.

## Suggested Next Tasks In Order

1. Add parser fixtures for namespace-heavy Nintex XML.
2. Add expression translation module with unit tests.
3. Add generator support for richer `If` branch scaffold structure.
4. Add optional import-prep manifest builder (environment placeholders).
5. Harden readiness scoring using weighted action criticality.
