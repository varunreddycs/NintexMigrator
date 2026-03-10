# nwf-to-powerautomate

`nwf-to-powerautomate` is a Python 3.11+ migration accelerator that parses Nintex `.nwf` workflow files and produces structured artifacts to speed up migration design for Power Automate / Logic Apps.

## Why This Project Exists

Real Nintex workflow migrations are rarely one-click conversions. This toolkit creates a repeatable engineering baseline:

- parse and normalize workflow structure
- map known actions using a configurable mapping file
- generate scaffold artifacts for implementation teams
- surface unsupported or low-confidence areas early

## Current Capabilities

- Safe XML loading with custom error handling
- Resilient parser for metadata, variables, constants, actions, branches, and conditions
- Preservation of unsupported/unknown constructs via raw XML snapshots
- Config-driven action mapping from Nintex to target Power Automate action types
- Generated artifacts:
  - `intermediate_workflow.json`
  - `migration_report.json`
  - `migration_report.md`
  - `power_automate_definition.json` (unless `--report-only`)
  - `powerautomate_migration_package.zip`
- Deterministic output file naming and UTF-8 JSON pretty printing

## Limitations

- Output flow JSON is scaffold-oriented and not guaranteed import-ready.
- Complex constructs such as task forms, state-machine style logic, and custom actions require manual migration.
- Expression translation is basic and requires implementation for enterprise parity.

## Install

```bash
python -m pip install -e .
python -m pip install -r requirements.txt
```

## Usage

```bash
python -m nwf_to_powerautomate.cli convert --input examples/sample_workflow.nwf --output out
```

Optional flags:

- `--verbose`
- `--report-only`
- `--fail-on-unsupported`
- `--workflow-name <name_override>`

Example with strict unsupported-action behavior:

```bash
python -m nwf_to_powerautomate.cli convert \
  --input examples/sample_workflow.nwf \
  --output out \
  --verbose \
  --fail-on-unsupported
```

## Output Artifacts

- `intermediate_workflow.json`: normalized model for engineering review and downstream processing.
- `migration_report.json`: machine-readable migration readiness and findings.
- `migration_report.md`: human-readable summary.
- `power_automate_definition.json`: starter flow scaffold with placeholders and source metadata.
- `powerautomate_migration_package.zip`: package containing generated artifacts.

## Extension Guidance

- Update mappings in `src/nwf_to_powerautomate/mapper/action_map.json`.
- Expand parser heuristics in `src/nwf_to_powerautomate/parser/nwf_parser.py` for schema variants.
- Add expression translators and connector-specific payload generation in generator layer.
- Keep unsupported elements preserved in intermediate artifacts for traceability.

## Disclaimer

This repository is a migration accelerator, not a guaranteed 1:1 converter. Output requires manual engineering review, tenant-specific connector setup, and validation in target environments.
