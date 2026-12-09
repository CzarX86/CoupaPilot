from types import SimpleNamespace

import pytest

from src.gui.api import AppAPI


@pytest.mark.parametrize(
    ("platform", "frozen", "expected"),
    [
        ("win32", True, True),
        ("win32", False, False),
        ("darwin", True, False),
        ("linux", True, False),
    ],
)
def test_app_settings_identifies_only_frozen_windows_builds(
    monkeypatch: pytest.MonkeyPatch,
    platform: str,
    frozen: bool,
    expected: bool,
) -> None:
    api = object.__new__(AppAPI)
    api._read_settings = lambda: {"auth_browser": "auto"}
    api._is_python_portable = lambda: False
    api._application_version = lambda: "1.0.0"
    api.default_download_dir = "/tmp/downloads"
    api.auth_service = SimpleNamespace(browser_options=lambda _selected: {"available": []})

    monkeypatch.setattr("src.gui.api.sys.platform", platform)
    monkeypatch.setattr("src.gui.api.sys.frozen", frozen, raising=False)

    settings = AppAPI.get_app_settings(api)

    assert settings["windows_portable"] is expected
