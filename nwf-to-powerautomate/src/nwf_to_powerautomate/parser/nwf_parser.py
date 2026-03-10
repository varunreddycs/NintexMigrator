"""Parser for extracting a normalized workflow model from .nwf XML."""

from __future__ import annotations

import itertools
import logging
import xml.etree.ElementTree as ET
from typing import Iterable

from nwf_to_powerautomate.exceptions import WorkflowParseError
from nwf_to_powerautomate.models import (
    ActionBranch,
    ActionModel,
    ConditionModel,
    UnsupportedItem,
    VariableModel,
    WorkflowMetadata,
    WorkflowModel,
)
from nwf_to_powerautomate.parser.xml_loader import XMLDocument

LOGGER = logging.getLogger(__name__)


class NwfParser:
    """Parse Nintex workflow XML to a resilient intermediate model."""

    VARIABLE_NODE_NAMES = {"Variable", "WorkflowVariable", "Var"}
    CONSTANT_NODE_NAMES = {"Constant", "Const"}
    CONDITION_NODE_NAMES = {"Condition", "Rule", "Expression"}
    BRANCH_NODE_NAMES = {"Branch", "Then", "Else", "Case", "Otherwise"}
    ACTION_CONTAINER_NAMES = {"Actions", "ActionCollection", "ActivityCollection", "Steps"}
    POSSIBLE_ACTION_NAMES = {
        "Action",
        "Activity",
        "Step",
        "Task",
        "RunIf",
        "Condition",
        "Loop",
        "ForEach",
        "SendNotification",
        "SendEmail",
        "SetVariable",
        "BuildString",
        "CreateItem",
        "UpdateItem",
        "Pause",
        "Delay",
        "WebRequest",
        "CallHttp",
    }
    KNOWN_COMPLEX_UNSUPPORTED = {"FlexiTask", "StateMachine", "StartEventReceiver", "TaskForm"}

    def __init__(self) -> None:
        self._id_counter = itertools.count(1)

    def parse(self, document: XMLDocument, workflow_name_override: str | None = None) -> WorkflowModel:
        try:
            root = document.root
            workflow_name = (
                workflow_name_override
                or root.attrib.get("Name")
                or root.attrib.get("WorkflowName")
                or self._find_first_text(root, {"Name", "WorkflowName"})
                or document.source_path.stem
            )

            metadata = WorkflowMetadata(
                source_file=str(document.source_path),
                workflow_name=workflow_name,
                description=self._find_first_text(root, {"Description", "Summary"}),
                author=self._find_first_text(root, {"Author", "CreatedBy"}),
                version=self._find_first_text(root, {"Version"}),
                root_attributes=dict(root.attrib),
                root_metadata=document.root_metadata,
            )

            variables = self._parse_variable_like(root, self.VARIABLE_NODE_NAMES)
            constants = self._parse_variable_like(root, self.CONSTANT_NODE_NAMES)
            actions, action_warnings = self._parse_actions(root, path="/Workflow")
            unsupported_items = self._parse_unsupported_complex_nodes(root)

            return WorkflowModel(
                metadata=metadata,
                variables=variables,
                constants=constants,
                actions=actions,
                unsupported_items=unsupported_items,
                warnings=action_warnings,
            )
        except Exception as exc:  # pragma: no cover - safety net for unknown schemas
            raise WorkflowParseError(
                f"Failed to parse workflow XML model: {document.source_path}"
            ) from exc

    def _parse_variable_like(self, root: ET.Element, node_names: set[str]) -> list[VariableModel]:
        items: list[VariableModel] = []
        seen_names: set[str] = set()
        for element in root.iter():
            if self._local_name(element.tag) not in node_names:
                continue

            name = (
                element.attrib.get("Name")
                or element.attrib.get("DisplayName")
                or self._find_first_text(element, {"Name"})
            )
            if not name:
                continue

            if name in seen_names:
                continue
            seen_names.add(name)

            items.append(
                VariableModel(
                    name=name,
                    var_type=element.attrib.get("Type") or element.attrib.get("DataType"),
                    default_value=element.attrib.get("Default") or self._find_first_text(element, {"Default"}),
                    scope=element.attrib.get("Scope"),
                    raw_attributes=dict(element.attrib),
                )
            )
        return items

    def _parse_actions(self, root: ET.Element, path: str) -> tuple[list[ActionModel], list[str]]:
        warnings: list[str] = []
        action_nodes: list[ET.Element] = []

        for element in root.iter():
            local = self._local_name(element.tag)
            if local in self.ACTION_CONTAINER_NAMES:
                action_nodes.extend(list(element))

        if not action_nodes:
            # TODO: Schema variants may encode actions under custom container names.
            warnings.append("No explicit action container found; attempting direct root child scan.")
            action_nodes = list(root)

        actions: list[ActionModel] = []
        for node in action_nodes:
            parsed = self._parse_action_node(node, f"{path}/{self._local_name(node.tag)}")
            if parsed is not None:
                actions.append(parsed)
        return actions, warnings

    def _parse_action_node(self, element: ET.Element, path: str) -> ActionModel | None:
        local = self._local_name(element.tag)

        declared_type = (
            element.attrib.get("Type")
            or element.attrib.get("ActionType")
            or element.attrib.get("Class")
            or local
        )

        name = (
            element.attrib.get("Name")
            or element.attrib.get("DisplayName")
            or self._find_first_text(element, {"Name", "Title"})
            or declared_type
        )

        if not self._looks_like_action(local, declared_type, name):
            return None

        action_id = element.attrib.get("Id") or element.attrib.get("ID") or f"act_{next(self._id_counter)}"
        conditions = self._parse_conditions(element)
        branches = self._parse_branches(element, path)
        child_actions = self._parse_child_actions(element, path)

        params = {
            key: value
            for key, value in element.attrib.items()
            if key not in {"Id", "ID", "Name", "DisplayName"}
        }
        params.update(self._extract_simple_child_text(element))

        assigned_users = self._extract_recipients(element, {"assignedto", "assignee", "user"})
        email_recipients = self._extract_recipients(element, {"to", "cc", "email", "recipient"})

        return ActionModel(
            action_id=action_id,
            name=name,
            action_type=declared_type,
            parameters=params,
            assigned_users=assigned_users,
            email_recipients=email_recipients,
            conditions=conditions,
            branches=branches,
            child_actions=child_actions,
            source_path=path,
            raw_xml=ET.tostring(element, encoding="unicode"),
        )

    def _parse_conditions(self, element: ET.Element) -> list[ConditionModel]:
        conditions: list[ConditionModel] = []
        for child in element.iter():
            if self._local_name(child.tag) not in self.CONDITION_NODE_NAMES:
                continue
            conditions.append(
                ConditionModel(
                    expression=(child.text or "").strip() or child.attrib.get("Expression"),
                    operator=child.attrib.get("Operator"),
                    left_value=child.attrib.get("Left") or child.attrib.get("LeftValue"),
                    right_value=child.attrib.get("Right") or child.attrib.get("RightValue"),
                    raw_xml=ET.tostring(child, encoding="unicode"),
                )
            )
        return conditions

    def _parse_branches(self, element: ET.Element, parent_path: str) -> list[ActionBranch]:
        branches: list[ActionBranch] = []
        for branch_node in element:
            local = self._local_name(branch_node.tag)
            if local not in self.BRANCH_NODE_NAMES:
                continue

            branch_name = branch_node.attrib.get("Name") or local
            branch_actions: list[ActionModel] = []
            for branch_child in list(branch_node):
                parsed = self._parse_action_node(
                    branch_child,
                    f"{parent_path}/{self._local_name(element.tag)}/{branch_name}",
                )
                if parsed is not None:
                    branch_actions.append(parsed)
            branches.append(ActionBranch(branch_name=branch_name, actions=branch_actions))
        return branches

    def _parse_child_actions(self, element: ET.Element, parent_path: str) -> list[ActionModel]:
        children: list[ActionModel] = []
        for child in list(element):
            local = self._local_name(child.tag)
            if local in self.BRANCH_NODE_NAMES:
                continue
            if local in self.ACTION_CONTAINER_NAMES:
                for nested in list(child):
                    parsed = self._parse_action_node(
                        nested,
                        f"{parent_path}/{self._local_name(element.tag)}/{self._local_name(nested.tag)}",
                    )
                    if parsed is not None:
                        children.append(parsed)
        return children

    def _parse_unsupported_complex_nodes(self, root: ET.Element) -> list[UnsupportedItem]:
        unsupported: list[UnsupportedItem] = []
        for element in root.iter():
            local = self._local_name(element.tag)
            declared_type = (
                element.attrib.get("Type")
                or element.attrib.get("ActionType")
                or element.attrib.get("Class")
                or ""
            )
            if (
                local not in self.KNOWN_COMPLEX_UNSUPPORTED
                and declared_type not in self.KNOWN_COMPLEX_UNSUPPORTED
            ):
                continue
            unsupported.append(
                UnsupportedItem(
                    kind="complex-construct",
                    identifier=element.attrib.get("Name") or declared_type or local,
                    reason=(
                        "Unsupported complex Nintex construct detected: "
                        f"{declared_type or local}"
                    ),
                    recommendation="Capture business behavior and re-implement using child flows and approvals.",
                    raw_xml=ET.tostring(element, encoding="unicode"),
                )
            )
        return unsupported

    def _extract_simple_child_text(self, element: ET.Element) -> dict[str, str]:
        values: dict[str, str] = {}
        for child in list(element):
            if list(child):
                continue
            text = (child.text or "").strip()
            if not text:
                continue
            key = self._local_name(child.tag)
            values.setdefault(key, text)
        return values

    def _extract_recipients(self, element: ET.Element, keys: set[str]) -> list[str]:
        collected: set[str] = set()

        for attr, value in element.attrib.items():
            if any(key in attr.lower() for key in keys) and value:
                collected.add(value.strip())

        for child in element.iter():
            local = self._local_name(child.tag).lower()
            if any(key in local for key in keys):
                text = (child.text or "").strip()
                if text:
                    collected.add(text)

        return sorted(collected)

    def _looks_like_action(self, local: str, action_type: str, action_name: str) -> bool:
        checks = [local, action_type, action_name]
        normalized = " ".join(checks).lower()
        if local in self.POSSIBLE_ACTION_NAMES:
            return True
        return any(
            token in normalized
            for token in [
                "action",
                "task",
                "email",
                "notification",
                "variable",
                "item",
                "condition",
                "delay",
                "pause",
                "http",
                "query",
            ]
        )

    def _find_first_text(self, root: ET.Element, node_names: Iterable[str]) -> str | None:
        node_names = set(node_names)
        for node in root.iter():
            if self._local_name(node.tag) not in node_names:
                continue
            text = (node.text or "").strip()
            if text:
                return text
        return None

    @staticmethod
    def _local_name(tag: str) -> str:
        return tag.split("}", 1)[-1] if "}" in tag else tag
