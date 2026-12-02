import allure
import pytest
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.home_page import HomePage
from android_ui_automation.pages.text_fields_page import TextFieldsPage


@pytest.mark.ui
@allure.epic("Android UI automation")
@allure.feature("Screen navigation")
def test_navigate_from_home_to_text_fields(driver: WebDriver) -> None:
    home_page = HomePage(driver)
    views_menu = home_page.open_category("Views")
    views_menu.open_item("TextFields")

    text_fields_page = TextFieldsPage(driver)
    assert text_fields_page.wait_for_element(text_fields_page.INPUT_FIELD).is_displayed()


@pytest.mark.ui
@allure.epic("Android UI automation")
@allure.feature("Back navigation")
def test_back_returns_to_views_menu(driver: WebDriver) -> None:
    home_page = HomePage(driver)
    views_menu = home_page.open_category("Views")
    views_menu.open_item("TextFields")
    text_fields_page = TextFieldsPage(driver)

    previous_screen = text_fields_page.go_back((AppiumBy.ACCESSIBILITY_ID, "TextFields"))

    assert previous_screen.is_displayed()
