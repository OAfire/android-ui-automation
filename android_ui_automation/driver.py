from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.common.exceptions import WebDriverException

from android_ui_automation.settings import AppiumSettings

APP_PACKAGE = "io.appium.android.apis"
APP_ACTIVITY = "io.appium.android.apis.ApiDemos"


def create_driver(settings: AppiumSettings) -> webdriver.Remote:
    device_udid = _ready_device_udid(settings.device_udid)
    _check_appium_server(settings.server_url)

    if settings.app_path is not None and not settings.app_path.is_file():
        pytest.fail(
            f"ApiDemos APK not found at {settings.app_path}. Download it with "
            "`.\\scripts\\download_apidemos.ps1` or correct --app-path/APIDEMOS_APK.",
            pytrace=False,
        )

    options = UiAutomator2Options()
    options.load_capabilities(
        {
            "platformName": "Android",
            "appium:automationName": "UiAutomator2",
            "appium:deviceName": settings.device_name,
            "appium:udid": device_udid,
            "appium:appPackage": APP_PACKAGE,
            "appium:appActivity": APP_ACTIVITY,
            "appium:noReset": False,
            "appium:autoGrantPermissions": True,
            "appium:newCommandTimeout": 120,
        }
    )
    if settings.platform_version:
        options.set_capability("appium:platformVersion", settings.platform_version)
    if settings.app_path is not None:
        options.set_capability("appium:app", str(settings.app_path.resolve()))

    try:
        return webdriver.Remote(command_executor=settings.server_url, options=options)
    except WebDriverException as error:
        pytest.fail(
            "Could not create an Appium session. Confirm ApiDemos is installed (or set "
            "--app-path), UiAutomator2 is installed on the Appium server, and the device "
            f"is available. Appium reported: {error}",
            pytrace=False,
        )


def _find_adb() -> str:
    adb = shutil.which("adb")
    if adb:
        return adb

    sdk_root = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if sdk_root:
        adb_path = Path(sdk_root) / "platform-tools" / ("adb.exe" if os.name == "nt" else "adb")
        if adb_path.is_file():
            return str(adb_path)

    local_app_data = os.environ.get("LOCALAPPDATA")
    if os.name == "nt" and local_app_data:
        adb_path = Path(local_app_data) / "Android" / "Sdk" / "platform-tools" / "adb.exe"
        if adb_path.is_file():
            return str(adb_path)

    pytest.fail(
        "Android Debug Bridge (adb) was not found. Install Android SDK Platform-Tools, "
        "set ANDROID_HOME/ANDROID_SDK_ROOT, or add adb to PATH.",
        pytrace=False,
    )


def _ready_device_udid(requested_udid: str | None) -> str:
    try:
        result = subprocess.run(
            [_find_adb(), "devices", "-l"],
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(
            "`adb devices -l` timed out. Check the Android SDK and ADB server.",
            pytrace=False,
        )

    if result.returncode != 0:
        pytest.fail(
            f"`adb devices -l` failed with exit code {result.returncode}: {result.stderr.strip()}",
            pytrace=False,
        )

    devices = [
        fields[:2]
        for line in result.stdout.splitlines()
        if len(fields := line.split()) >= 2 and fields[0] != "List"
    ]

    if requested_udid:
        requested_device = next((device for device in devices if device[0] == requested_udid), None)
        if requested_device is None:
            pytest.fail(
                f"Android device {requested_udid!r} is not listed by adb. "
                f"Connected devices: {result.stdout.strip() or 'none'}.",
                pytrace=False,
            )
        if requested_device[1] != "device":
            pytest.fail(
                f"Android device {requested_udid!r} is {requested_device[1]!r}, not ready. "
                "Authorize USB debugging or restart the emulator, then check `adb devices -l`.",
                pytrace=False,
            )
        return requested_udid

    ready_devices = [device for device in devices if device[1] == "device"]
    if len(ready_devices) == 1:
        return ready_devices[0][0]
    if len(ready_devices) > 1:
        pytest.fail(
            "More than one Android device is connected. Set ANDROID_DEVICE_UDID or pass "
            "--device-udid to choose one.",
            pytrace=False,
        )

    pytest.fail(
        "No ready Android device was found. Start an emulator or connect and authorize a "
        "phone, then check `adb devices -l`. "
        f"Connected devices: {result.stdout.strip() or 'none'}.",
        pytrace=False,
    )


def _check_appium_server(server_url: str) -> None:
    parsed_url = urlsplit(server_url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        pytest.fail(
            f"Invalid Appium server URL {server_url!r}. Use an absolute http(s) URL, "
            "for example http://127.0.0.1:4723.",
            pytrace=False,
        )

    status_url = f"{server_url.rstrip('/')}/status"
    try:
        with urlopen(status_url, timeout=3) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError) as error:
        pytest.fail(
            f"Appium server is unavailable at {server_url!r}. Start Appium or set "
            f"APPIUM_SERVER_URL/--appium-server. Details: {error}",
            pytrace=False,
        )
    except json.JSONDecodeError as error:
        pytest.fail(
            f"Appium returned invalid JSON from {status_url!r}: {error}",
            pytrace=False,
        )

    status = payload.get("value", {})
    if status.get("ready") is False:
        message = status.get("message", "The server is not ready.")
        pytest.fail(f"Appium server at {server_url!r} is not ready: {message}", pytrace=False)
