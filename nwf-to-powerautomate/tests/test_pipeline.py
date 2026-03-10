from pathlib import Path

from nwf_to_powerautomate.pipeline.convert_pipeline import ConvertPipeline


def test_pipeline_runs_end_to_end(tmp_path: Path) -> None:
    result = ConvertPipeline().run(
        input_path=Path("examples/sample_workflow.nwf"),
        output_dir=tmp_path,
    )

    assert Path(result.intermediate_json_path).exists()
    assert Path(result.report_json_path).exists()
    assert Path(result.report_markdown_path).exists()
    assert result.scaffold_json_path is not None
    assert Path(result.scaffold_json_path).exists()
    assert Path(result.package_zip_path).exists()
