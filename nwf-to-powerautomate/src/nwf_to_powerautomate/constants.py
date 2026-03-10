"""Project-wide constants."""

from pathlib import Path

APP_NAME = "nwf-to-powerautomate"
DEFAULT_MAPPING_FILE = Path(__file__).resolve().parent / "mapper" / "action_map.json"

INTERMEDIATE_FILENAME = "intermediate_workflow.json"
REPORT_JSON_FILENAME = "migration_report.json"
REPORT_MD_FILENAME = "migration_report.md"
SCAFFOLD_FILENAME = "power_automate_definition.json"
PACKAGE_FILENAME = "powerautomate_migration_package.zip"

LOW_CONFIDENCE_THRESHOLD = 0.75
