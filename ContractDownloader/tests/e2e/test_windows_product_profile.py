"""Browser-level coverage for the Windows-only reduced navigation profile."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any, Iterator

import pytest
from playwright.sync_api import Page, expect, sync_playwright


INIT_BRIDGE_SCRIPT = """
window.pywebview = { api: new Proxy({}, {
  get: (_target, name) => (...args) => window.__pw_api_call(name, args)
}) };
window.addEventListener('pywebviewready', () => window.dispatchEvent(new Event('pywebviewready')));
"""


@dataclass
class ProfileBridge:
    windows_portable: bool
    download_dir: str

    def call(self, method: str, _args: list[Any]) -> Any:
        if method == "get_app_settings":
            return {
                "windows_portable": self.windows_portable,
                "python_portable": False,
                "language": "en",
                "font_scale": 1.1,
                "download_root": self.download_dir,
                "concurrency": 4,
                "retry_attempts": 1,
                "msg_processing": "convert_extract",
                "deduplicate_files": True,
                "auto_updates": False,
                "retention": "all",
                "auth_browser": "auto",
                "auth_browsers": {"available": []},
                "version": "ui-test",
            }
        if method == "get_default_download_directory":
            return self.download_dir
        if method == "get_concurrency_estimates":
            return {}
        if method == "get_powerbi_po_columns":
            return {"success": True, "columns": [], "updated_at": None}
        if method == "get_powerbi_po_column_selection":
            return {"success": True, "columns": []}
        if method == "save_powerbi_po_column_selection":
            return {"success": True}
        if method == "get_powerbi_supplier_cache":
            return {"success": True, "suppliers": []}
        if method == "get_powerbi_management_hierarchy_cache":
            return {"success": True, "paths": []}
        if method == "get_powerbi_po_date_range":
            return {"success": True, "min_date": None, "max_date": None}
        if method == "get_powerbi_purchase_families":
            return {"success": True, "families": [], "hierarchy": []}
        if method == "get_powerbi_status":
            return {"authenticated": False, "available": False, "message": "Test profile"}
        if method == "check_auth":
            return {"authenticated": True, "state": "cached", "message": "Test session"}
        if method == "check_updates":
            return {"success": True, "update_available": False}
        return {"success": True}


@contextmanager
def product_page(
    tmp_path: Path,
    name: str,
    windows_portable: bool,
) -> Iterator[tuple[Page, list[str]]]:
    run_dir = tmp_path / name
    run_dir.mkdir()
    bridge = ProfileBridge(windows_portable, str(run_dir / "downloads"))
    Path(bridge.download_dir).mkdir()
    web_root = Path(__file__).resolve().parents[2] / "src" / "gui" / "web"
    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(*args, directory=str(web_root), **kwargs)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    page_errors: list[str] = []

    try:
        with sync_playwright() as playwright:
            browser_type = playwright.chromium
            if not Path(browser_type.executable_path).exists():
                pytest.skip("Playwright Chromium runtime is not installed")
            browser = browser_type.launch(headless=True)
            page = browser.new_page()
            page.set_default_timeout(10000)
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.expose_function("__pw_api_call", bridge.call)
            page.add_init_script(INIT_BRIDGE_SCRIPT)
            page.goto(f"http://127.0.0.1:{server.server_port}/index.html", wait_until="domcontentloaded")
            page.wait_for_function(
                "version => document.querySelector('#sidebar-version')?.textContent.includes(version)",
                arg="ui-test",
            )
            try:
                yield page, page_errors
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


@pytest.mark.parametrize("windows_portable", [True, False])
def test_product_profile_only_hides_lab_and_powerbi_run_choice(
    tmp_path: Path,
    windows_portable: bool,
) -> None:
    with product_page(tmp_path, f"profile-{windows_portable}", windows_portable) as (page, page_errors):
        lab_button = page.locator("#btn-lab")
        powerbi_choice = page.locator('[data-input-method="powerbi"]')
        excel_choice = page.locator('[data-input-method="excel"]')

        if windows_portable:
            expect(lab_button).to_be_hidden()
            expect(powerbi_choice).to_be_hidden()
            expect(excel_choice).to_be_visible()

            excel_choice.click()
            expect(page.locator("#excel-input-method-panel")).to_be_visible()
            expect(page.locator("#btn-download-template")).to_be_visible()

            powerbi_choice.dispatch_event("click")
            lab_button.dispatch_event("click")
            expect(powerbi_choice).to_be_hidden()
            expect(page.locator("#powerbi-input-method-panel")).to_be_hidden()
            expect(page.locator("#screen-new")).to_be_visible()
            expect(page.locator("#screen-lab")).to_be_hidden()
        else:
            expect(lab_button).to_be_visible()
            expect(powerbi_choice).to_be_visible()
            expect(excel_choice).to_be_visible()

            powerbi_choice.click()
            expect(page.locator("#powerbi-input-method-panel")).to_be_visible()
            lab_button.click()
            expect(page.locator("#screen-lab")).to_be_visible()

        assert not page_errors, page_errors
