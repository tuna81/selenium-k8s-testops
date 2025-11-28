import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from src.pages.careers_page import CareersPage
from src.pages.home_page import HomePage
from src.pages.qa_jobs_page import QAJobsPage


def test_home_page_opens(driver, base_url, wait_timeout):
    home_page = HomePage(driver, wait_timeout)
    home_page.open_home(base_url)

    assert home_page.is_loaded(), "Insider home page should load and show logo or title."


def test_careers_sections_exist(driver, base_url, wait_timeout):
    home_page = HomePage(driver, wait_timeout)
    home_page.open_home(base_url)
    home_page.navigate_to_careers()

    careers_page = CareersPage(driver, wait_timeout)
    assert careers_page.is_loaded(), "Careers page should be loaded."
    assert careers_page.locations_section_visible(), "Locations section should be visible."
    assert careers_page.teams_section_visible(), "Teams section should be visible."
    assert careers_page.life_at_insider_section_visible(), "Life at Insider section should be visible."


def test_filter_qa_jobs(driver, base_url, wait_timeout):
    qa_page = QAJobsPage(driver, wait_timeout)
    qa_page.open_filtered_qa_jobs(
        base_url=base_url, location_text="Istanbul, Turkiye", department_text="Quality Assurance"
    )

    assert qa_page.is_jobs_list_visible(), "Jobs list or no-result state should be visible."


def test_filtered_jobs_have_correct_details(driver, base_url, wait_timeout):
    qa_page = QAJobsPage(driver, wait_timeout)
    qa_page.open_filtered_qa_jobs(
        base_url=base_url, location_text="Istanbul, Turkiye", department_text="Quality Assurance"
    )
    jobs = qa_page.get_job_details()

    assert qa_page.is_jobs_list_visible(), "Jobs list or no-result state should be visible."
    for job in jobs:
        assert "Quality Assurance" in job["title"], "Job title should include 'Quality Assurance'."
        assert "Quality Assurance" in job["department"], "Job department should include 'Quality Assurance'."
        assert "Istanbul, Turkiye" in job["location"], "Job location should include 'Istanbul, Turkiye'."


def test_view_role_redirects_to_lever(driver, base_url, wait_timeout):
    qa_page = QAJobsPage(driver, wait_timeout)
    qa_page.open_filtered_qa_jobs(
        base_url=base_url, location_text="Istanbul, Turkiye", department_text="Quality Assurance"
    )
    cards = qa_page.wait_for_job_cards(minimum=1, timeout=wait_timeout)

    if not cards:
        pytest.skip("No QA jobs available to validate View Role redirect.")

    existing_handles = driver.window_handles.copy()
    qa_page.click_view_role(cards[0])
    new_handle = qa_page.wait_for_new_window(existing_handles, timeout=wait_timeout)
    driver.switch_to.window(new_handle)

    WebDriverWait(driver, wait_timeout).until(EC.url_contains("jobs.lever.co"))
