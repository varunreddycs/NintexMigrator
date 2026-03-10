"""XML loading and root-level metadata extraction."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from nwf_to_powerautomate.exceptions import XMLLoadError

LOGGER = logging.getLogger(__name__)


@dataclass
class XMLDocument:
    source_path: Path
    tree: ET.ElementTree
    root: ET.Element
    namespaces: dict[str, str]
    root_metadata: dict[str, str]


class XMLLoader:
    """Load .nwf XML content safely and collect basic metadata."""

    def load(self, source_path: Path) -> XMLDocument:
        if not source_path.exists() or not source_path.is_file():
            raise XMLLoadError(f"Input file does not exist: {source_path}")

        LOGGER.debug("Loading XML document from %s", source_path)
        try:
            raw_data = source_path.read_bytes()
        except OSError as exc:
            raise XMLLoadError(f"Unable to read file: {source_path}") from exc

        if not raw_data.strip():
            raise XMLLoadError(f"Input file is empty: {source_path}")

        try:
            tree = ET.ElementTree(ET.fromstring(raw_data))
        except ET.ParseError as exc:
            raise XMLLoadError(
                f"File is not valid XML or has malformed XML content: {source_path}"
            ) from exc

        root = tree.getroot()
        if root is None:
            raise XMLLoadError(f"XML document has no root element: {source_path}")

        namespaces = self._detect_namespaces(source_path)
        root_metadata = self._extract_root_metadata(root)

        return XMLDocument(
            source_path=source_path,
            tree=tree,
            root=root,
            namespaces=namespaces,
            root_metadata=root_metadata,
        )

    def _detect_namespaces(self, source_path: Path) -> dict[str, str]:
        namespaces: dict[str, str] = {}
        try:
            events: Iterator[tuple[str, tuple[str, str]]] = ET.iterparse(
                source_path, events=("start-ns",)
            )
            for _, namespace in events:
                prefix, uri = namespace
                namespaces[prefix or "default"] = uri
        except ET.ParseError:
            # Namespaces are optional for this project and parsing already succeeded.
            LOGGER.debug("Namespace iteration failed; continuing without namespace map")
        return namespaces

    def _extract_root_metadata(self, root: ET.Element) -> dict[str, str]:
        metadata: dict[str, str] = dict(root.attrib)
        for child in list(root):
            child_name = self._local_name(child.tag)
            text = (child.text or "").strip()
            if text:
                metadata.setdefault(child_name, text)
        return metadata

    @staticmethod
    def _local_name(tag: str) -> str:
        return tag.split("}", 1)[-1] if "}" in tag else tag
