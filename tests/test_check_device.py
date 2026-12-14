import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from check_device import find_versions, verdict


def test_find_versions_walks_nested_json():
    data = {"name": "Sala", "detail": {"cast_firmware": "3.78.540761"}}
    assert find_versions(data) == ["3.78.540761"]


def test_compatible_firmware():
    assert verdict(["3.78.540761"]).startswith("COMPATIBLE")


def test_incompatible_firmware_branch():
    assert verdict(["3.79.564706"]).startswith("NO compatible")


def test_unknown_firmware():
    assert verdict(["1.2.3"]).startswith("DESCONOCIDO")
    assert verdict([]).startswith("DESCONOCIDO")
