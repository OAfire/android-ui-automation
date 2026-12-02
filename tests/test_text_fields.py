import allure
import pytest
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.home_page import HomePage
from android_ui_automation.pages.text_fields_page import TextFieldsPage


@pytest.mark.ui
@allure.epic("Android UI automation")
@allure.feature("Text entry")
def test_entered_text_is_visible_in_the_text_field(driver: WebDriver) -> None:
    home_page = HomePage(driver)
    views_menu = home_page.open_category("Views")
    views_menu.open_item("TextFields")
    text_fields_page = TextFieldsPage(driver)

    entered_text = "mobile QA"

    assert text_fields_page.enter_and_read_text(entered_text) == entered_text
