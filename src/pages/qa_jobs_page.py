from __future__ import annotations

import time
from typing import Dict, List, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from src.pages.base_page import BasePage


class QAJobsPage(BasePage):
    JOB_LIST_CONTAINER = (By.ID, "jobs-list")
    NO_JOB_MESSAGE = (By.CSS_SELECTOR, "#jobs-list .no-job-result")
    JOB_CARD = (By.CSS_SELECTOR, "#jobs-list .position-list-item")
    JOB_TITLE = (By.CSS_SELECTOR, ".position-title")
    JOB_DEPARTMENT = (By.CSS_SELECTOR, ".position-department")
    JOB_LOCATION = (By.CSS_SELECTOR, ".position-location")
    SELECT2_LOCATION_BOX = (
        By.XPATH,
        "//span[@role='combobox' and @aria-labelledby='select2-filter-by-location-container']",
    )
    SELECT2_LOCATION_RESULTS = (By.ID, "select2-filter-by-location-results")

    def __init__(self, driver, wait_timeout: int = 20) -> None:
        super().__init__(driver, wait_timeout)

    def open_filtered_qa_jobs(self, base_url: str, location_text: str, department_text: str) -> None:
        department_param = department_text.lower().replace(" ", "")
        location_param = location_text.lower().replace(",", "").replace(" ", "-")
        url = (
            f"{base_url.rstrip('/')}/careers/open-positions/"
            f"?department={department_param}&location={location_param}"
        )
        self.open(url)
        self.accept_cookies_if_present()
        self.dismiss_popups_if_present()
        WebDriverWait(self.driver, self.wait_timeout).until(EC.presence_of_element_located(self.JOB_LIST_CONTAINER))
        self.select_location(location_text)
        self.wait_for_job_cards(minimum=0, timeout=self.wait_timeout + 10)

    def select_location(self, location_text: str) -> None:
        combo = WebDriverWait(self.driver, self.wait_timeout).until(
            EC.element_to_be_clickable(self.SELECT2_LOCATION_BOX)
        )
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", combo)
        combo.click()
        WebDriverWait(self.driver, self.wait_timeout).until(
            EC.visibility_of_element_located(self.SELECT2_LOCATION_RESULTS)
        )
        option_xpath = f"//ul[@id='select2-filter-by-location-results']//li[normalize-space()='{location_text}']"
        option = WebDriverWait(self.driver, self.wait_timeout).until(
            EC.element_to_be_clickable((By.XPATH, option_xpath))
        )
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", option)
        try:
            option.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", option)
        WebDriverWait(self.driver, self.wait_timeout).until(
            EC.text_to_be_present_in_element((By.ID, "select2-filter-by-location-container"), location_text)
        )

    def get_job_details(self) -> List[Dict[str, str]]:
        details: List[Dict[str, str]] = []
        for card in self.driver.find_elements(*self.JOB_CARD):
            try:
                title = card.find_element(*self.JOB_TITLE).text
                department = card.find_element(*self.JOB_DEPARTMENT).text
                location = card.find_element(*self.JOB_LOCATION).text
            except Exception:
                continue
            details.append(
                {
                    "title": title,
                    "department": department,
                    "location": location,
                }
            )
        return details

    def is_jobs_list_visible(self) -> bool:
        return self.is_visible(self.JOB_LIST_CONTAINER, timeout=self.wait_timeout) or self.is_visible(
            self.NO_JOB_MESSAGE, timeout=self.wait_timeout
        )

    def wait_for_job_cards(self, minimum: int = 1, timeout: Optional[int] = None) -> List:
        wait_secs = timeout or (self.wait_timeout + 10)
        end_time = time.time() + wait_secs
        last_cards: List = []
        while time.time() < end_time:
            try:
                container = self.driver.find_element(*self.JOB_LIST_CONTAINER)
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", container)
            except Exception:
                pass
            cards = self.driver.find_elements(*self.JOB_CARD)
            last_cards = cards
            if len(cards) >= minimum:
                return cards
            time.sleep(0.5)
        return last_cards

    def job_cards(self) -> List:
        return self.driver.find_elements(*self.JOB_CARD)

    def click_view_role(self, card=None) -> None:
        target = card if card is not None else None
        if target is None:
            cards = self.job_cards()
            if not cards:
                raise ValueError("No job cards available to click.")
            target = cards[0]
        link = target.find_element(By.CSS_SELECTOR, "a[href*='jobs.lever.co'], a[href*='lever.co']")
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", link)
        try:
            link.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", link)
