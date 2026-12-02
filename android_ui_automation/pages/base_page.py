from __future__ import annotations

from typing import Any

from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait

Locator = tuple[str, str]


class BasePage:
    def __init__(self, driver: WebDriver, timeout: float = 10) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def wait_for_element(self, locator: Locator) -> Any:
        return self.wait.until(conditions.visibility_of_element_located(locator))

    def click(self, locator: Locator) -> Any:
        element = self.wait.until(conditions.element_to_be_clickable(locator))
        element.click()
        return element

    def enter_text(self, locator: Locator, text: str) -> None:
        field = self.wait_for_element(locator)
        field.clear()
        field.send_keys(text)

    def wait_for_value(self, locator: Locator, value: str, attribute: str = "text") -> Any:
        return self.wait.until(
            lambda driver: (
                element
                if (element := driver.find_element(*locator)).get_attribute(attribute) == value
                else False
            )
        )

    def wait_for_text(self, locator: Locator, text: str) -> Any:
        return self.wait.until(
            lambda driver: (
                element if (element := driver.find_element(*locator)).text == text else False
            )
        )

    def go_back(self, expected_previous_screen: Locator) -> Any:
        self.driver.back()
        return self.wait_for_element(expected_previous_screen)
