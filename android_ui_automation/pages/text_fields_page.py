from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.base_page import BasePage


class TextFieldsPage(BasePage):
    INPUT_FIELD = (AppiumBy.ID, "io.appium.android.apis:id/edit")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)
        self.wait_for_element(self.INPUT_FIELD)

    def enter_and_read_text(self, text: str) -> str:
        self.enter_text(self.INPUT_FIELD, text)
        return self.wait_for_value(self.INPUT_FIELD, text).get_attribute("text")
