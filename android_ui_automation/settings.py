from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from pytest import Config


@dataclass(frozen=True)
class AppiumSettings:
    server_url: str
    device_name: str
    device_udid: str | None
    platform_version: str | None
    app_path: Path | None

    @classmethod
    def from_pytest_config(cls, config: Config) -> AppiumSettings:
        app_path_option = config.getoption("app_path")
        app_path_value = app_path_option or os.environ.get("APIDEMOS_APK")
        app_path = Path(app_path_value).expanduser() if app_path_value else None
        device_udid = config.getoption("device_udid") or os.environ.get("ANDROID_DEVICE_UDID")
        platform_version = config.getoption("platform_version") or os.environ.get(
            "ANDROID_PLATFORM_VERSION"
        )

        return cls(
            server_url=(
                config.getoption("appium_server")
                or os.environ.get("APPIUM_SERVER_URL")
                or "http://127.0.0.1:4723"
            ),
            device_name=(
                config.getoption("device_name")
                or os.environ.get("ANDROID_DEVICE_NAME")
                or "Android Emulator"
            ),
            device_udid=device_udid,
            platform_version=platform_version,
            app_path=app_path,
        )
