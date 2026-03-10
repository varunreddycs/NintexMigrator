from pathlib import Path

from nwf_to_powerautomate.mapper.action_mapper import ActionMapper
from nwf_to_powerautomate.parser.nwf_parser import NwfParser
from nwf_to_powerautomate.parser.xml_loader import XMLLoader


def test_mapper_returns_supported_and_unsupported() -> None:
    model = NwfParser().parse(XMLLoader().load(Path("examples/sample_workflow.nwf")))
    result = ActionMapper().map_workflow(model)

    assert len(result.mapped_actions) >= 3
    assert any(item.kind == "complex-construct" for item in result.unsupported_items)
