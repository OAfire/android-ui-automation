from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.base_page import BasePage


class AlertDialogsPage(BasePage):
    LIST_DIALOG_BUTTON = (AppiumBy.ID, "io.appium.android.apis:id/select_button")
    LIST_DIALOG_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Command one")',
    )
    DIALOG_MESSAGE = (AppiumBy.ID, "android:id/message")
    DIALOG_CONFIRM_BUTTON = (AppiumBy.ID, "android:id/button1")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)
        self.wait_for_element(self.LIST_DIALOG_BUTTON)

    def choose_first_list_item(self) -> str:
        self.click(self.LIST_DIALOG_BUTTON)
        self.click(self.LIST_DIALOG_OPTION)
        expected_message = "You selected: 0 , Command one"
        message = self.wait_for_text(self.DIALOG_MESSAGE, expected_message).text
        self.click(self.DIALOG_CONFIRM_BUTTON)
        self.wait_for_element(self.LIST_DIALOG_BUTTON)
        return message
