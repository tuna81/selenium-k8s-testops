from __future__ import annotations

from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from src.pages.base_page import BasePage


class HomePage(BasePage):
    LOGO = (By.CSS_SELECTOR, "a.navbar-brand")
    NAVBAR = (
        By.XPATH,
        "//nav[@id='navigation' or contains(@class,'navbar')][.//a[contains(@class,'navbar-brand')]]",
    )
    COMPANY_LOCATORS = [
        (By.XPATH, "//nav[@id='navigation']//a[contains(@class,'dropdown-toggle') and normalize-space()='Company']"),
        (
            By.XPATH,
            "//nav[@id='navigation']//li[contains(@class,'nav-item')]/a[normalize-space()='Company']",
        ),
        (
            By.XPATH,
            "//nav[contains(@class,'navbar')]//*[self::a or self::button or self::span][normalize-space()='Company']",
        ),
    ]
    CAREERS_LOCATORS = [
        (
            By.XPATH,
            "//nav[@id='navigation']//div[contains(@class,'dropdown-menu')]//a[contains(@href,'/careers') and (contains(normalize-space(),'Careers') or contains(normalize-space(),\"We're Hiring\"))]",
        ),
        (
            By.XPATH,
            "//nav[@id='navigation']//a[contains(@href,'/careers') and contains(@class,'dropdown-sub')]",
        ),
        (
            By.XPATH,
            "//nav[contains(@class,'navbar')]//a[contains(@href,'/careers') and (contains(.,'Careers') or contains(.,\"We're Hiring\"))]",
        ),
    ]

    def __init__(self, driver, wait_timeout: int = 20) -> None:
        super().__init__(driver, wait_timeout)

    def open_home(self, base_url: str) -> None:
        self.open(base_url)
        self.accept_cookies_if_present()
        self.dismiss_popups_if_present()

    def is_loaded(self) -> bool:
        return "Insider" in (self.driver.title or "") or self.is_visible(self.LOGO)

    def navigate_to_careers(self) -> None:
        self.driver.set_window_size(1280, 720)
        self._wait_page_loaded()
        WebDriverWait(self.driver, self.wait_timeout).until(EC.presence_of_element_located(self.NAVBAR))

        for _ in range(2):
            self.accept_cookies_if_present()
            self.dismiss_popups_if_present()

        company_menu = self._find_first_clickable(self.COMPANY_LOCATORS)

        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", company_menu)
        except Exception:
            pass

        try:
            ActionChains(self.driver).move_to_element(company_menu).pause(0.3).click(company_menu).perform()
        except Exception:
            self.driver.execute_script("arguments[0].click();", company_menu)

        careers_link = self._find_first_clickable(self.CAREERS_LOCATORS)

        self._click_with_fallback(careers_link)

        WebDriverWait(self.driver, self.wait_timeout).until(EC.url_contains("/careers"))

    def _find_first_clickable(self, locators):
        last_exc = None
        for locator in locators:
            try:
                return WebDriverWait(self.driver, self.wait_timeout).until(EC.element_to_be_clickable(locator))
            except Exception as exc:
                last_exc = exc
                continue
        if last_exc:
            raise last_exc
        raise TimeoutError("No clickable element found for provided locators.")

    def _click_with_fallback(self, element) -> None:
        try:
            element.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", element)

    def _wait_page_loaded(self) -> None:
        WebDriverWait(self.driver, self.wait_timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
