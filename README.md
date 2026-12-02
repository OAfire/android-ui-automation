# Android UI Automation

A small Mobile QA portfolio project that drives the official Appium ApiDemos Android app with Python, pytest, Appium, and the UiAutomator2 driver. The tests launch the app, navigate real screens, enter and verify text, interact with a dialog, and go back. Page Objects keep screen locators and actions separate from test assertions.

> **Execution status:** UI tests have **not yet been run on an Android device** in this environment. Python checks and collection are not evidence that the app flows pass. The GitHub Actions workflow runs code-quality and test-collection checks only; it does not start an emulator or execute UI tests.

## Requirements

- Python 3.10 or newer.
- Node.js and npm, for the Appium server.
- Android Studio or Android SDK command-line tools, with Android SDK Platform-Tools (`adb`), an emulator system image/API level 26 or newer, and a configured AVD; alternatively, use a USB-debugging-enabled Android phone.
- Appium 2 or newer and its UiAutomator2 driver.
- Allure CLI, only if you want to render an HTML report.

ApiDemos v6.0.18 declares Android `minSdk` 26 and application ID `io.appium.android.apis`. The project launches its `.ApiDemos` activity. The text-field, dialog, and menu locators were checked against the source at the matching v6.0.18 release tag.

## Setup

### 1. Create a Python environment

PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[quality]"
```

### 2. Install ApiDemos v6.0.18

The APK is downloaded from the official [Appium android-apidemos v6.0.18 release](https://github.com/appium/android-apidemos/releases/tag/v6.0.18). It is deliberately excluded from Git.

```powershell
.\scripts\download_apidemos.ps1
Get-FileHash .\apps\ApiDemos-debug.apk -Algorithm SHA256
$env:APIDEMOS_APK = (Resolve-Path .\apps\ApiDemos-debug.apk).Path
```

The script verifies the release's published SHA-256 digest before keeping the APK:

```text
a9eecf37b26cd084855c530db81c2bb1b91f4c1b095a04f47aa7c20e2791f686
```

Alternatively, install the downloaded APK yourself with `adb install .\apps\ApiDemos-debug.apk` and leave `APIDEMOS_APK` unset. Do not commit the APK.

### 3. Prepare the Android device

Start an AVD in Android Studio Device Manager, or connect and authorize a phone with USB debugging enabled. Check the connection:

```powershell
adb devices -l
```

If Android SDK variables are not already configured:

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
$env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
$env:Path = "$env:ANDROID_HOME\platform-tools;$env:ANDROID_HOME\emulator;$env:Path"
```

For multiple connected devices, set the exact serial shown by `adb devices -l`:

```powershell
$env:ANDROID_DEVICE_UDID = "emulator-5554"
```

### 4. Install and start Appium

```powershell
npm install --global appium
appium driver install uiautomator2
appium driver doctor uiautomator2
appium --address 127.0.0.1 --port 4723
```

Keep the Appium server running in its own terminal. The test fixture checks the server and ADB device before creating a session and reports actionable setup errors if either is unavailable.

## Run the tests

In another terminal, with the Python environment activated:

```powershell
pytest
```

Configuration can be supplied through environment variables or pytest options; command-line options take precedence:

| Setting | Environment variable | Pytest option | Default |
| --- | --- | --- | --- |
| Appium server URL | `APPIUM_SERVER_URL` | `--appium-server` | `http://127.0.0.1:4723` |
| Device name | `ANDROID_DEVICE_NAME` | `--device-name` | `Android Emulator` |
| Device serial (recommended for phones or multiple devices) | `ANDROID_DEVICE_UDID` | `--device-udid` | Automatically uses the only ready ADB device |
| Android version | `ANDROID_PLATFORM_VERSION` | `--platform-version` | Not set |
| APK path (optional; installs the app for the session) | `APIDEMOS_APK` | `--app-path` | Assumes ApiDemos is already installed |

Example:

```powershell
pytest -v --device-name "Pixel 4 XL" --device-udid "emulator-5554" `
  --app-path ".\apps\ApiDemos-debug.apk"
```

Each test creates its own Appium session and quits it afterward. The app is launched afresh for every test. Locators use the app's accessibility descriptions, Android resource IDs, and UiAutomator text selectors. Explicit waits are used instead of fixed-duration sleeps.

## Scenarios

1. Launch ApiDemos and verify the home list is present.
2. Navigate from the home list through **Views** to **TextFields**.
3. Enter text into the verified `edit` field and assert the resulting value.
4. Open **App → Alert Dialogs**, choose **Command one**, and verify the resulting dialog message before dismissing it.
5. Press Back from **TextFields** and verify the previous **Views** list returns.

Each test starts from a separate session, so it does not depend on another test's navigation or input.

## Allure reports and failure artifacts

Run tests with Allure result collection enabled:

```powershell
pytest --alluredir test-results\allure-results --clean-alluredir
allure serve test-results\allure-results
```

When a test fails after a session is established, the fixture saves a PNG screenshot and the Appium page-source XML under `test-results\failures\`. The same artifacts are attached to the Allure result. Test results, reports, screenshots, page sources, APKs, and local environments are ignored by Git; do not put real personal data into test inputs.

## Code quality and CI

```powershell
ruff check .
ruff format --check .
python -m compileall android_ui_automation tests
pytest --collect-only -q
```

The GitHub Actions workflow runs these Python quality and collection checks on Python 3.11 and 3.12. It does **not** install Android SDK components, start an emulator, connect a phone, or claim that any UI scenario passed. A green CI run does not replace running `pytest` against a real Android device.

## Test strategy and limitations

**Covered:** application startup, representative menu navigation, text entry and result validation, native dialog interaction, and device Back navigation. Test setup checks ADB and Appium availability, and failed test runs preserve screenshots and the accessibility/page-source tree.

**Limitations:** this is a focused smoke/functional portfolio suite, not a full ApiDemos regression suite. It targets the English sample-app labels, the Android native UI, and a single active device per pytest invocation. It does not cover permissions, rotations, accessibility audits, network conditions, Android versions beyond a basic compatibility check, or parallel devices. UiAutomator2 selectors and native dialog rendering can vary with platform/API versions.

**Good next scenarios:** verify cancellation and positive confirmation for additional alert dialogs, test input length and multiple text fields, exercise rotation and app relaunch, add accessibility assertions, and run a scheduled device-matrix job on managed Android emulators.

## Troubleshooting

- **`adb` not found:** install Android SDK Platform-Tools and set `ANDROID_HOME` or add `platform-tools` to `PATH`.
- **No Android device is ready:** start the AVD or authorize USB debugging on the phone; check `adb devices -l`. For multiple devices, set `ANDROID_DEVICE_UDID`.
- **`unauthorized` / `offline` device:** accept the USB debugging prompt on the phone, reconnect, or restart the affected emulator.
- **Appium connection refused:** start Appium and check `APPIUM_SERVER_URL`. Include `/wd/hub` only if the server is configured to use that base path.
- **UiAutomator2 driver missing:** run `appium driver install uiautomator2`, then `appium driver doctor uiautomator2`.
- **App not found or fails to start:** download and verify the v6.0.18 APK, set `APIDEMOS_APK` / `--app-path`, or install it with `adb install`.
- **Element wait times out:** confirm the app locale is English, the ApiDemos version is v6.0.18, the selected page is correct, and inspect the saved screenshot and XML source in `test-results\failures\`.
