from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver

from android_ui_automation.pages.base_page import BasePage
from android_ui_automation.pages.menu_page import MenuPage


class HomePage(BasePage):
    APP_ITEM = (AppiumBy.ACCESSIBILITY_ID, "App")
    VIEWS_ITEM = (AppiumBy.ACCESSIBILITY_ID, "Views")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)
        self.wait_for_element(self.APP_ITEM)

    def is_loaded(self) -> bool:
        return self.wait_for_element(self.VIEWS_ITEM).is_displayed()

    def open_category(self, name: str) -> MenuPage:
        self.click((AppiumBy.ACCESSIBILITY_ID, name))
        return MenuPage(self.driver)
