from __future__ import annotations

from typing import List, Optional, Tuple

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


Locator = Tuple[str, str]


class BasePage:
    def __init__(self, driver: WebDriver, wait_timeout: int = 20) -> None:
        self.driver = driver
        self.wait_timeout = wait_timeout

    def open(self, url: str) -> None:
        self.driver.get(url)

    def wait_for(self, condition, timeout: Optional[int] = None):
        return WebDriverWait(self.driver, timeout or self.wait_timeout).until(condition)

    def wait_for_element(self, locator: Locator, timeout: Optional[int] = None):
        return self.wait_for(EC.presence_of_element_located(locator), timeout)

    def wait_for_clickable(self, locator: Locator, timeout: Optional[int] = None):
        return self.wait_for(EC.element_to_be_clickable(locator), timeout)

    def find(self, locator: Locator):
        return self.driver.find_element(*locator)

    def find_all(self, locator: Locator) -> List:
        return self.driver.find_elements(*locator)

    def click(self, locator: Locator, timeout: Optional[int] = None) -> None:
        element = self.wait_for_clickable(locator, timeout)
        element.click()

    def get_text(self, locator: Locator, timeout: Optional[int] = None) -> str:
        element = self.wait_for_element(locator, timeout)
        return element.text

    def is_visible(self, locator: Locator, timeout: Optional[int] = None) -> bool:
        try:
            self.wait_for(EC.visibility_of_element_located(locator), timeout)
            return True
        except Exception:
            return False

    def accept_cookies_if_present(self) -> bool:
        candidates = [
            (By.ID, "wt-cli-accept-btn"),
            (By.CSS_SELECTOR, "a#wt-cli-accept-btn"),
            (By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'accept')]"),
            (By.XPATH, "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'accept')]"),
        ]
        for locator in candidates:
            try:
                elem = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable(locator))
                elem.click()
                return True
            except Exception:
                continue
        return False

    def dismiss_popups_if_present(self) -> None:
        candidates = [
            (By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'accept')]"),
            (By.XPATH, "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'accept')]"),
            (By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'allow')]"),
            (By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'got it')]"),
            (By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'understand')]"),
            (By.CSS_SELECTOR, "button[aria-label='Close'], button[aria-label='close'], button[aria-label='dismiss']"),
            (By.CSS_SELECTOR, "div[role='dialog'] button.close, div[role='dialog'] .close"),
            (By.CSS_SELECTOR, "a#wt-cli-accept-btn"),
        ]

        for locator in candidates:
            try:
                elem = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable(locator))
                elem.click()
                WebDriverWait(self.driver, 1).until_not(EC.element_to_be_clickable(locator))
            except Exception:
                continue

    def wait_for_new_window(self, existing_handles: List[str], timeout: Optional[int] = None) -> str:
        self.wait_for(EC.number_of_windows_to_be(len(existing_handles) + 1), timeout)
        new_handles = [h for h in self.driver.window_handles if h not in existing_handles]
        return new_handles[0] if new_handles else self.driver.window_handles[-1]
