from appium.webdriver.common.appiumby import AppiumBy

from android_ui_automation.pages.base_page import BasePage


class MenuPage(BasePage):
    def open_item(self, name: str) -> None:
        self.click((AppiumBy.ACCESSIBILITY_ID, name))
