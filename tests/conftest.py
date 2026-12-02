from __future__ import annotations

import re
from pathlib import Path

import allure
import pytest
from appium.webdriver.webdriver import WebDriver
from pytest import Config, Parser

from android_ui_automation.driver import create_driver
from android_ui_automation.settings import AppiumSettings


def pytest_addoption(parser: Parser) -> None:
    group = parser.getgroup("appium")
    group.addoption(
        "--appium-server",
        dest="appium_server",
        default=None,
        help="Appium server URL (default: APPIUM_SERVER_URL or http://127.0.0.1:4723).",
    )
    group.addoption(
        "--device-name",
        dest="device_name",
        default=None,
        help="Android device name (default: ANDROID_DEVICE_NAME or 'Android Emulator').",
    )
    group.addoption(
        "--device-udid",
        dest="device_udid",
        default=None,
        help="ADB serial of the target device (default: ANDROID_DEVICE_UDID or the only device).",
    )
    group.addoption(
        "--platform-version",
        dest="platform_version",
        default=None,
        help="Android platform version (default: ANDROID_PLATFORM_VERSION).",
    )
    group.addoption(
        "--app-path",
        dest="app_path",
        default=None,
        help=(
            "Path to ApiDemos v6.0.18 APK (default: APIDEMOS_APK; otherwise app must be installed)."
        ),
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


def _save_failure_artifacts(driver: WebDriver, nodeid: str) -> None:
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", nodeid).strip("_")[:120] or "test"
    artifact_dir = Path("test-results") / "failures"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    screenshot = driver.get_screenshot_as_png()
    page_source = driver.page_source
    screenshot_path = artifact_dir / f"{safe_name}.png"
    source_path = artifact_dir / f"{safe_name}.xml"
    screenshot_path.write_bytes(screenshot)
    source_path.write_text(page_source, encoding="utf-8")

    allure.attach(
        screenshot,
        name="Failure screenshot",
        attachment_type=allure.attachment_type.PNG,
    )
    allure.attach(
        page_source,
        name="Failure page source",
        attachment_type=allure.attachment_type.XML,
    )


@pytest.fixture
def driver(request: pytest.FixtureRequest, pytestconfig: Config) -> WebDriver:
    settings = AppiumSettings.from_pytest_config(pytestconfig)
    session = create_driver(settings)

    try:
        yield session
    finally:
        try:
            report = getattr(request.node, "rep_call", None)
            if report is not None and report.failed:
                _save_failure_artifacts(session, request.node.nodeid)
        finally:
            session.quit()
