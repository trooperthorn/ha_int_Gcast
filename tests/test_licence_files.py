"""Keep the licence files that ship in cast.zip in step with the root copies.

HACS installs only the contents of cast.zip, which is built from
custom_components/cast. The Apache License 2.0 requires a copy of the licence
and the NOTICE text to travel with the code, so both files are kept inside the
integration folder as byte copies of the root files. These tests fail if one
copy is edited without the other, or if the release archive stops carrying
them.
"""

from pathlib import Path
import sys
import zipfile

import pytest

REPOSITORY = Path(__file__).resolve().parents[1]
INTEGRATION = REPOSITORY / "custom_components" / "cast"
LICENCE_FILES = ("LICENSE", "NOTICE.md")


@pytest.mark.parametrize("name", LICENCE_FILES)
def test_integration_copy_matches_root(name: str) -> None:
    """The copy inside the integration folder is byte-identical to the root file."""
    assert (INTEGRATION / name).read_bytes() == (REPOSITORY / name).read_bytes()


def test_root_licence_is_apache() -> None:
    """The root LICENSE is the Apache License 2.0 that NOTICE.md and the README name."""
    text = (REPOSITORY / "LICENSE").read_text(encoding="ascii")
    assert text.lstrip().startswith("Apache License")
    assert "Version 2.0, January 2004" in text


def test_release_archive_carries_licence_files(tmp_path: Path) -> None:
    """cast.zip, the HACS install unit, contains LICENSE and NOTICE.md at its root."""
    sys.path.insert(0, str(REPOSITORY / "scripts"))
    try:
        from build_release_artifacts import build_archive
    finally:
        sys.path.remove(str(REPOSITORY / "scripts"))

    output = tmp_path / "cast.zip"
    build_archive(REPOSITORY, output)
    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        for name in LICENCE_FILES:
            assert name in names
            assert archive.read(name) == (REPOSITORY / name).read_bytes()
