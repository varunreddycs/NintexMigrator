from pathlib import Path

from nwf_to_powerautomate.parser.nwf_parser import NwfParser
from nwf_to_powerautomate.parser.xml_loader import XMLLoader


def test_parser_extracts_metadata_and_actions() -> None:
    source = Path("examples/sample_workflow.nwf")
    xml_doc = XMLLoader().load(source)
    model = NwfParser().parse(xml_doc)

    assert model.metadata.workflow_name == "Employee_Onboarding"
    assert len(model.variables) >= 2
    assert len(model.actions) >= 3
    assert any(item.identifier == "Custom Provision" for item in model.unsupported_items)
