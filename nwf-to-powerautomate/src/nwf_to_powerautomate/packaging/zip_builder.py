"""Build ZIP package for generated migration artifacts."""

from __future__ import annotations

import zipfile
from pathlib import Path

from nwf_to_powerautomate.constants import PACKAGE_FILENAME


class ZipBuilder:
    """Assemble generated files into a deterministic ZIP package."""

    def build(self, output_dir: Path, files: list[Path]) -> Path:
        zip_path = output_dir / PACKAGE_FILENAME
        with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for file in files:
                if file.exists() and file.is_file():
                    archive.write(file, arcname=file.name)
        return zip_path
