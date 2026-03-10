"""Generate normalized intermediate workflow JSON artifacts."""

from __future__ import annotations

from pathlib import Path

from nwf_to_powerautomate.constants import INTERMEDIATE_FILENAME
from nwf_to_powerautomate.models import WorkflowModel
from nwf_to_powerautomate.utils import write_json_file


class IntermediateJsonGenerator:
    """Writes a normalized intermediate workflow representation."""

    def generate(self, workflow: WorkflowModel, output_dir: Path) -> Path:
        payload = {
            "metadata": workflow.metadata,
            "variables": workflow.variables,
            "constants": workflow.constants,
            "actions": workflow.actions,
            "unsupported_items": workflow.unsupported_items,
            "warnings": workflow.warnings,
        }
        return write_json_file(output_dir / INTERMEDIATE_FILENAME, payload)
