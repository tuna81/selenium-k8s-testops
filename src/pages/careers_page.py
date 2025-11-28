from __future__ import annotations

from selenium.webdriver.common.by import By

from src.pages.base_page import BasePage


class CareersPage(BasePage):
    LOCATIONS_SECTION = (By.XPATH, "//h3[contains(normalize-space(),'Our Locations') or contains(normalize-space(),'Locations')]")
    TEAMS_SECTION = (By.XPATH, "//a[contains(@class,'loadmore') and contains(.,'See all teams')]")
    LIFE_AT_INSIDER_SECTION = (By.XPATH, "//h2[contains(normalize-space(),'Life at Insider')]")
    HERO_TITLE = (By.XPATH, "//h1[contains(.,'Careers') or contains(.,'careers')]")

    def __init__(self, driver, wait_timeout: int = 20) -> None:
        super().__init__(driver, wait_timeout)

    def is_loaded(self) -> bool:
        return "careers" in self.driver.current_url.lower() or self.is_visible(self.HERO_TITLE)

    def locations_section_visible(self) -> bool:
        return self.is_visible(self.LOCATIONS_SECTION, timeout=self.wait_timeout)

    def teams_section_visible(self) -> bool:
        return self.is_visible(self.TEAMS_SECTION, timeout=self.wait_timeout)

    def life_at_insider_section_visible(self) -> bool:
        return self.is_visible(self.LIFE_AT_INSIDER_SECTION, timeout=self.wait_timeout)
