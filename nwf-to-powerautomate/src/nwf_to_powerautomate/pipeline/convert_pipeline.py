"""High-level conversion pipeline orchestration."""

from __future__ import annotations

import logging
from pathlib import Path

from nwf_to_powerautomate.exceptions import MigrationError, PipelineError
from nwf_to_powerautomate.generator.intermediate_json_generator import IntermediateJsonGenerator
from nwf_to_powerautomate.generator.power_automate_generator import PowerAutomateGenerator
from nwf_to_powerautomate.generator.report_generator import ReportGenerator
from nwf_to_powerautomate.mapper.action_mapper import ActionMapper
from nwf_to_powerautomate.models import PipelineResult
from nwf_to_powerautomate.packaging.zip_builder import ZipBuilder
from nwf_to_powerautomate.parser.nwf_parser import NwfParser
from nwf_to_powerautomate.parser.xml_loader import XMLLoader
from nwf_to_powerautomate.utils import ensure_directory

LOGGER = logging.getLogger(__name__)


class ConvertPipeline:
    """Coordinates the end-to-end workflow conversion process."""

    def __init__(self) -> None:
        self.xml_loader = XMLLoader()
        self.parser = NwfParser()
        self.mapper = ActionMapper()
        self.intermediate_generator = IntermediateJsonGenerator()
        self.report_generator = ReportGenerator()
        self.power_automate_generator = PowerAutomateGenerator()
        self.zip_builder = ZipBuilder()

    def run(
        self,
        input_path: Path,
        output_dir: Path,
        report_only: bool = False,
        fail_on_unsupported: bool = False,
        workflow_name_override: str | None = None,
    ) -> PipelineResult:
        try:
            output_dir = ensure_directory(output_dir)

            LOGGER.info("Loading XML from %s", input_path)
            xml_doc = self.xml_loader.load(input_path)

            LOGGER.info("Parsing workflow XML")
            workflow_model = self.parser.parse(xml_doc, workflow_name_override)

            LOGGER.info("Mapping actions")
            mapping_result = self.mapper.map_workflow(workflow_model, fail_on_unsupported=fail_on_unsupported)

            LOGGER.info("Generating intermediate JSON")
            intermediate_path = self.intermediate_generator.generate(workflow_model, output_dir)

            LOGGER.info("Generating migration report")
            report_json_path, report_md_path = self.report_generator.generate(
                workflow_model,
                mapping_result,
                output_dir,
            )

            scaffold_path: Path | None = None
            if not report_only:
                LOGGER.info("Generating Power Automate scaffold JSON")
                scaffold_path = self.power_automate_generator.generate(
                    workflow_model,
                    mapping_result,
                    output_dir,
                )

            files_to_package = [
                intermediate_path,
                report_json_path,
                report_md_path,
            ]
            if scaffold_path is not None:
                files_to_package.append(scaffold_path)

            LOGGER.info("Packaging artifacts")
            zip_path = self.zip_builder.build(output_dir, files_to_package)

            return PipelineResult(
                intermediate_json_path=str(intermediate_path),
                report_json_path=str(report_json_path),
                report_markdown_path=str(report_md_path),
                scaffold_json_path=str(scaffold_path) if scaffold_path else None,
                package_zip_path=str(zip_path),
            )
        except MigrationError:
            raise
        except Exception as exc:
            raise PipelineError("Conversion pipeline failed unexpectedly.") from exc
