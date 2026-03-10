"""Generate Power Automate / Logic Apps style scaffold JSON."""

from __future__ import annotations

from pathlib import Path

from nwf_to_powerautomate.constants import SCAFFOLD_FILENAME
from nwf_to_powerautomate.models import MappingResult, WorkflowModel
from nwf_to_powerautomate.utils import sanitize_action_name, write_json_file


class PowerAutomateGenerator:
    """Build scaffold flow definition from mapped actions."""

    def generate(self, workflow: WorkflowModel, mapping_result: MappingResult, output_dir: Path) -> Path:
        actions: dict[str, dict] = {}
        connection_references: dict[str, dict] = {}

        previous_action_key: str | None = None
        for mapped in mapping_result.mapped_actions:
            if not mapped.supported or not mapped.target_action_type:
                continue
            action_key = f"A{mapped.order:03d}_{sanitize_action_name(mapped.source_action_name)}"
            action_obj = {
                "type": mapped.target_action_type,
                "metadata": {
                    "sourceNintexActionId": mapped.source_action_id,
                    "sourceNintexActionName": mapped.source_action_name,
                    "sourceNintexActionType": mapped.source_action_type,
                    "mappingConfidence": mapped.confidence,
                    "manualReviewRequired": mapped.manual_review_required,
                    "mappingNotes": mapped.notes,
                    "scaffoldOnly": True,
                },
                "inputs": {
                    "placeholder": "TODO: Replace with tenant-specific action inputs",
                    "sourceParameters": mapped.parameters,
                },
                "runAfter": {previous_action_key: ["Succeeded"]} if previous_action_key else {},
            }
            actions[action_key] = action_obj
            previous_action_key = action_key

            connector_hint = self._infer_connector_hint(mapped.target_action_type)
            if connector_hint:
                connection_references.setdefault(
                    connector_hint,
                    {
                        "connectionName": "TODO-connection-name",
                        "api": {
                            "id": f"/providers/Microsoft.PowerApps/apis/{connector_hint}"
                        },
                    },
                )

        payload = {
            "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2019-05-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0",
            "parameters": {
                "$connections": {
                    "defaultValue": {},
                    "type": "Object",
                }
            },
            "triggers": {
                "manual": {
                    "type": "Request",
                    "kind": "Http",
                    "inputs": {
                        "schema": {},
                    },
                }
            },
            "actions": actions,
            "outputs": {},
            "x-migrationMetadata": {
                "sourceWorkflowName": workflow.metadata.workflow_name,
                "warning": "Scaffold only. This definition is not guaranteed import-ready without manual remediation.",
            },
            "x-connectionReferences": connection_references,
        }
        return write_json_file(output_dir / SCAFFOLD_FILENAME, payload)

    def _infer_connector_hint(self, target_action_type: str) -> str | None:
        normalized = target_action_type.lower()
        if "sharepoint" in normalized:
            return "shared_sharepointonline"
        if "email" in normalized or "approval" in normalized:
            return "shared_office365"
        if normalized == "http":
            return "shared_http"
        return None
