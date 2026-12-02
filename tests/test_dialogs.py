import allure
import pytest
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.alert_dialogs_page import AlertDialogsPage
from android_ui_automation.pages.home_page import HomePage


@pytest.mark.ui
@allure.epic("Android UI automation")
@allure.feature("Native dialogs")
def test_selecting_a_dialog_item_displays_the_selection(driver: WebDriver) -> None:
    home_page = HomePage(driver)
    app_menu = home_page.open_category("App")
    app_menu.open_item("Alert Dialogs")
    alert_dialogs_page = AlertDialogsPage(driver)

    result_message = alert_dialogs_page.choose_first_list_item()

    assert result_message == "You selected: 0 , Command one"
