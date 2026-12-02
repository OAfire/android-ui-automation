import allure
import pytest
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.home_page import HomePage


@pytest.mark.ui
@allure.epic("Android UI automation")
@allure.feature("Application launch")
def test_launch_displays_apidemos_home_screen(driver: WebDriver) -> None:
    home_page = HomePage(driver)

    assert home_page.is_loaded()
