"""Generate migration report artifacts."""

from __future__ import annotations

from pathlib import Path

from nwf_to_powerautomate.constants import REPORT_JSON_FILENAME, REPORT_MD_FILENAME
from nwf_to_powerautomate.models import MappingResult, WorkflowModel
from nwf_to_powerautomate.utils import percentage, write_json_file


class ReportGenerator:
    """Produces JSON and markdown reports for migration readiness and findings."""

    def generate(self, workflow: WorkflowModel, mapping_result: MappingResult, output_dir: Path) -> tuple[Path, Path]:
        total_actions = len(mapping_result.mapped_actions) + len(mapping_result.unsupported_items)
        supported_actions = len(mapping_result.mapped_actions)
        unsupported_actions = len(mapping_result.unsupported_items)
        low_confidence = [m for m in mapping_result.mapped_actions if m.confidence < 0.75]

        readiness_score = max(
            0.0,
            percentage(supported_actions, max(total_actions, 1)) - (len(low_confidence) * 2.0),
        )

        remediation = [
            "Review unsupported actions and add explicit mappings where possible.",
            "Validate all low-confidence mappings with business owners.",
            "Replace scaffold placeholders with tenant-specific connection references and expressions.",
        ]

        payload = {
            "workflow_summary": {
                "workflow_name": workflow.metadata.workflow_name,
                "description": workflow.metadata.description,
                "source_file": workflow.metadata.source_file,
            },
            "counts": {
                "total_parsed_actions": total_actions,
                "supported_mappings": supported_actions,
                "unsupported_mappings": unsupported_actions,
                "low_confidence_mappings": len(low_confidence),
            },
            "readiness": {
                "estimated_migration_readiness_percent": readiness_score,
                "method": "(supported/total)*100 - (low_confidence_count*2)",
            },
            "supported_actions": mapping_result.mapped_actions,
            "unsupported_items": mapping_result.unsupported_items,
            "warnings": sorted(set(workflow.warnings + mapping_result.warnings)),
            "manual_remediation_notes": remediation,
            "recommended_next_steps": [
                "Confirm trigger model and target environment prerequisites.",
                "Implement expression translation for Nintex-specific formulas.",
                "Expand parser support for complex task forms and state-machine patterns.",
            ],
        }

        report_json = write_json_file(output_dir / REPORT_JSON_FILENAME, payload)
        report_md = self._write_markdown(payload, output_dir / REPORT_MD_FILENAME)
        return report_json, report_md

    def _write_markdown(self, payload: dict, markdown_path: Path) -> Path:
        counts = payload["counts"]
        lines = [
            "# Migration Report",
            "",
            f"- Workflow: {payload['workflow_summary']['workflow_name']}",
            f"- Source: {payload['workflow_summary']['source_file']}",
            f"- Estimated readiness: {payload['readiness']['estimated_migration_readiness_percent']}%",
            "",
            "## Summary",
            "",
            f"- Total parsed actions: {counts['total_parsed_actions']}",
            f"- Supported mappings: {counts['supported_mappings']}",
            f"- Unsupported mappings: {counts['unsupported_mappings']}",
            f"- Low-confidence mappings: {counts['low_confidence_mappings']}",
            "",
            "## Warnings",
            "",
        ]

        warnings = payload["warnings"] or ["None"]
        for warning in warnings:
            lines.append(f"- {warning}")

        lines.extend(["", "## Manual Remediation", ""])
        for note in payload["manual_remediation_notes"]:
            lines.append(f"- {note}")

        markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return markdown_path
