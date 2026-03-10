from pathlib import Path

from nwf_to_powerautomate.generator.intermediate_json_generator import IntermediateJsonGenerator
from nwf_to_powerautomate.generator.power_automate_generator import PowerAutomateGenerator
from nwf_to_powerautomate.generator.report_generator import ReportGenerator
from nwf_to_powerautomate.mapper.action_mapper import ActionMapper
from nwf_to_powerautomate.parser.nwf_parser import NwfParser
from nwf_to_powerautomate.parser.xml_loader import XMLLoader


def test_generators_create_output_files(tmp_path: Path) -> None:
    model = NwfParser().parse(XMLLoader().load(Path("examples/sample_workflow.nwf")))
    mapping_result = ActionMapper().map_workflow(model)

    intermediate = IntermediateJsonGenerator().generate(model, tmp_path)
    report_json, report_md = ReportGenerator().generate(model, mapping_result, tmp_path)
    scaffold = PowerAutomateGenerator().generate(model, mapping_result, tmp_path)

    assert intermediate.exists()
    assert report_json.exists()
    assert report_md.exists()
    assert scaffold.exists()
