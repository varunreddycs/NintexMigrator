"""Map normalized Nintex actions to target Power Automate scaffolding actions."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from nwf_to_powerautomate.constants import DEFAULT_MAPPING_FILE, LOW_CONFIDENCE_THRESHOLD
from nwf_to_powerautomate.exceptions import MappingError
from nwf_to_powerautomate.models import ActionModel, MappedAction, MappingResult, UnsupportedItem, WorkflowModel

LOGGER = logging.getLogger(__name__)


class ActionMapper:
    """Maps actions using a JSON configuration file."""

    def __init__(self, mapping_file: Path | None = None) -> None:
        self.mapping_file = mapping_file or DEFAULT_MAPPING_FILE
        self._mappings = self._load_mappings(self.mapping_file)

    def map_workflow(self, workflow: WorkflowModel, fail_on_unsupported: bool = False) -> MappingResult:
        mapped: list[MappedAction] = []
        unsupported: list[UnsupportedItem] = []
        warnings: list[str] = []

        flat_actions = self._flatten_actions(workflow.actions)
        for order, action in enumerate(flat_actions, start=1):
            mapping = self._resolve_mapping(action)
            if mapping is None:
                message = (
                    f"Unsupported action '{action.name}' ({action.action_type}) encountered at order {order}."
                )
                unsupported.append(
                    UnsupportedItem(
                        kind="action",
                        identifier=f"{action.action_id}:{action.name}",
                        reason=message,
                        recommendation="Add or refine entry in mapper/action_map.json and re-run.",
                        raw_xml=action.raw_xml,
                    )
                )
                continue

            confidence = float(mapping.get("confidence", 0.0))
            manual_review_required = bool(mapping.get("manual_review_required", True))
            mapped_action = MappedAction(
                source_action_id=action.action_id,
                source_action_name=action.name,
                source_action_type=action.action_type,
                target_action_type=str(mapping.get("target_action_type")),
                confidence=confidence,
                manual_review_required=manual_review_required,
                notes=str(mapping.get("notes", "")),
                supported=True,
                order=order,
                parameters=action.parameters,
            )
            mapped.append(mapped_action)

            if confidence < LOW_CONFIDENCE_THRESHOLD:
                warnings.append(
                    f"Low-confidence mapping for '{action.name}' ({action.action_type}) -> "
                    f"{mapped_action.target_action_type} ({confidence})."
                )

        unsupported.extend(workflow.unsupported_items)

        if unsupported and fail_on_unsupported:
            unsupported_list = ", ".join(item.identifier for item in unsupported)
            raise MappingError(f"Unsupported actions encountered: {unsupported_list}")

        return MappingResult(mapped_actions=mapped, unsupported_items=unsupported, warnings=warnings)

    def _load_mappings(self, file_path: Path) -> dict[str, dict[str, Any]]:
        if not file_path.exists():
            raise MappingError(f"Mapping file not found: {file_path}")

        try:
            payload = json.loads(file_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise MappingError(f"Mapping file contains invalid JSON: {file_path}") from exc

        if not isinstance(payload, list):
            raise MappingError("Mapping file must be a JSON array of mapping entries.")

        mappings: dict[str, dict[str, Any]] = {}
        for entry in payload:
            if not isinstance(entry, dict) or "nintex_action" not in entry:
                continue
            key = self._normalize(entry["nintex_action"])
            mappings[key] = entry
        LOGGER.debug("Loaded %d action mappings", len(mappings))
        return mappings

    def _resolve_mapping(self, action: ActionModel) -> dict[str, Any] | None:
        candidates = [action.name, action.action_type]
        for candidate in candidates:
            key = self._normalize(candidate)
            if key in self._mappings:
                return self._mappings[key]
        return self._fuzzy_lookup(candidates)

    def _fuzzy_lookup(self, candidates: list[str]) -> dict[str, Any] | None:
        normalized_candidates = [self._normalize(item) for item in candidates]
        for key, value in self._mappings.items():
            if any(candidate in key or key in candidate for candidate in normalized_candidates):
                return value
        return None

    def _flatten_actions(self, actions: list[ActionModel]) -> list[ActionModel]:
        flat: list[ActionModel] = []
        for action in actions:
            flat.append(action)
            for branch in action.branches:
                flat.extend(self._flatten_actions(branch.actions))
            flat.extend(self._flatten_actions(action.child_actions))
        return flat

    @staticmethod
    def _normalize(value: str) -> str:
        return " ".join(value.replace("_", " ").split()).strip().lower()
