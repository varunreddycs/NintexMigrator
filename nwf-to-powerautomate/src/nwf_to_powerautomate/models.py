"""Dataclasses representing intermediate and generated artifacts."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkflowMetadata:
    source_file: str
    workflow_name: str
    description: str | None = None
    author: str | None = None
    version: str | None = None
    root_attributes: dict[str, str] = field(default_factory=dict)
    root_metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class VariableModel:
    name: str
    var_type: str | None = None
    default_value: str | None = None
    scope: str | None = None
    raw_attributes: dict[str, str] = field(default_factory=dict)


@dataclass
class ConditionModel:
    expression: str | None = None
    operator: str | None = None
    left_value: str | None = None
    right_value: str | None = None
    raw_xml: str | None = None


@dataclass
class ActionBranch:
    branch_name: str
    actions: list["ActionModel"] = field(default_factory=list)


@dataclass
class ActionModel:
    action_id: str
    name: str
    action_type: str
    parameters: dict[str, Any] = field(default_factory=dict)
    assigned_users: list[str] = field(default_factory=list)
    email_recipients: list[str] = field(default_factory=list)
    conditions: list[ConditionModel] = field(default_factory=list)
    branches: list[ActionBranch] = field(default_factory=list)
    child_actions: list["ActionModel"] = field(default_factory=list)
    source_path: str | None = None
    raw_xml: str | None = None


@dataclass
class UnsupportedItem:
    kind: str
    identifier: str
    reason: str
    recommendation: str
    raw_xml: str | None = None


@dataclass
class WorkflowModel:
    metadata: WorkflowMetadata
    variables: list[VariableModel] = field(default_factory=list)
    constants: list[VariableModel] = field(default_factory=list)
    actions: list[ActionModel] = field(default_factory=list)
    unsupported_items: list[UnsupportedItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class MappedAction:
    source_action_id: str
    source_action_name: str
    source_action_type: str
    target_action_type: str | None
    confidence: float
    manual_review_required: bool
    notes: str
    supported: bool
    order: int
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class MappingResult:
    mapped_actions: list[MappedAction] = field(default_factory=list)
    unsupported_items: list[UnsupportedItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class PipelineResult:
    intermediate_json_path: str
    report_json_path: str
    report_markdown_path: str
    scaffold_json_path: str | None
    package_zip_path: str
