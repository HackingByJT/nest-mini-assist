import json
import urllib.error

import pytest

import check_device
from check_device import DeviceError, find_firmware, find_versions, main, verdict

DATA = ({"3.78.540761"}, ("3.79.",))


def test_find_versions_walks_nested_json():
    data = {"name": "Sala", "detail": {"cast_firmware": "3.78.540761"}}
    assert find_versions(data) == ["3.78.540761"]


def test_find_versions_ignores_ip_addresses():
    data = {"ip_address": "192.168.1.50", "cast_build_revision": "3.78.540761"}
    assert find_versions(data) == ["3.78.540761"]


def test_find_firmware_prefers_known_key_over_other_versions():
    data = {
        "cast_build_revision": "3.79.564706",
        "some_other_field": "3.78.540761",
    }
    assert find_firmware(data) == ("3.79.564706", "cast_build_revision")
    assert verdict(find_firmware(data)[0], DATA).startswith("NO compatible")


def test_find_firmware_looks_inside_detail():
    data = {"name": "Sala", "detail": {"cast_build_revision": "3.78.540761"}}
    assert find_firmware(data) == ("3.78.540761", "detail.cast_build_revision")


def test_find_firmware_fallback_only_when_unambiguous():
    assert find_firmware({"x": "v 3.78.540761"})[0] == "3.78.540761"
    firmware, source = find_firmware({"a": "3.78.540761", "b": "3.79.564706"})
    assert firmware is None
    assert "ambigua" in source


def test_compatible_firmware():
    assert verdict("3.78.540761", DATA).startswith("COMPATIBLE")


def test_incompatible_firmware_branch():
    assert verdict("3.79.564706", DATA).startswith("NO compatible")


def test_unknown_firmware():
    assert verdict("1.2.3", DATA).startswith("DESCONOCIDO")
    assert verdict(None, DATA).startswith("DESCONOCIDO")


def test_real_firmware_data_file_loads():
    compatible, prefixes = check_device.load_firmware_data()
    assert "3.78.540761" in compatible
    assert "3.79." in prefixes


def test_main_from_file_json(tmp_path, capsys):
    path = tmp_path / "eureka.json"
    path.write_text(json.dumps({"name": "Sala", "cast_build_revision": "3.78.540761"}))
    assert main(["--from-file", str(path), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["firmware"] == "3.78.540761"
    assert out["verdict"].startswith("COMPATIBLE")


def test_main_reports_unreachable_device_as_json(monkeypatch, capsys):
    def fail(*args, **kwargs):
        raise urllib.error.URLError("Connection refused")

    monkeypatch.setattr(check_device.urllib.request, "urlopen", fail)
    assert main(["192.0.2.1", "--json"]) == 1
    out = json.loads(capsys.readouterr().out)
    assert "Connection refused" in out["error"]
    assert out["hint"]


def test_fetch_reports_http_error(monkeypatch):
    def fail(url, *args, **kwargs):
        raise urllib.error.HTTPError(url, 401, "Unauthorized", None, None)

    monkeypatch.setattr(check_device.urllib.request, "urlopen", fail)
    with pytest.raises(DeviceError) as info:
        check_device.fetch_eureka_info("192.0.2.1")
    assert "401" in info.value.message
