# Architecture

## End-to-End Flow

1. CLI (`cli.py`) validates paths and arguments.
2. Pipeline (`pipeline/convert_pipeline.py`) orchestrates all steps.
3. XML Loader (`parser/xml_loader.py`) parses XML and extracts root metadata.
4. NWF Parser (`parser/nwf_parser.py`) creates normalized workflow model.
5. Action Mapper (`mapper/action_mapper.py`) maps Nintex actions to target actions.
6. Generators (`generator/*`) emit intermediate JSON, report artifacts, and scaffold flow definition.
7. Packaging (`packaging/zip_builder.py`) creates ZIP bundle for handoff.

## Parser Layer

- The parser is intentionally heuristic-based and schema-resilient.
- It captures:
  - workflow metadata
  - variables/constants
  - actions, conditions, and branches
  - unsupported complex constructs with raw XML
- Unknown schema details are not silently dropped; they are retained when possible.

## Mapping Layer

- Mapping config lives in `mapper/action_map.json`.
- Mappings include:
  - Nintex action name
  - target action type
  - confidence
  - manual review requirement
  - notes/recommendations
- Unsupported actions are surfaced in report output and optional strict mode can fail conversion.

## Generation Layer

- Intermediate JSON provides a stable contract for future tools and agents.
- Power Automate scaffold JSON includes:
  - trigger placeholder
  - ordered actions
  - run-after relationships
  - source action metadata and mapping confidence
  - connector reference placeholders
- Report generator emits JSON + markdown and computes readiness score.

## Packaging Layer

- ZIP package contains generated artifacts with deterministic names for traceable CI/CD or review handoff.

## Why Intermediate JSON Exists

- Decouples parsing from target platform generation.
- Enables debugging and incremental parser improvements.
- Supports additional exporters later (for example, documentation-only or different workflow engines).

## Extension Strategy

- Add parser support for new constructs while preserving backward compatibility in model fields.
- Keep mapping config externalized.
- Add specialized generators (e.g., environment-specific import manifests) without modifying parser internals.
- Maintain deterministic output names and stable report shape for automation compatibility.
