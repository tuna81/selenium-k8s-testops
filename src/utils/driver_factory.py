from __future__ import annotations

import os
from typing import Optional

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from src.utils.config import config


class DriverFactory:
    @staticmethod
    def _build_chrome_options(headless: bool) -> Options:
        options = Options()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-extensions")
        return options

    @classmethod
    def create_driver(cls, headless: Optional[bool] = None):
        use_headless = config.headless if headless is None else headless
        run_mode = os.getenv("RUN_MODE", "local").lower()
        if run_mode == "remote":
            remote_url = os.getenv("SELENIUM_REMOTE_URL", "http://chrome-node:4444/wd/hub")
            return cls._create_remote_driver(remote_url, use_headless)

        options = cls._build_chrome_options(use_headless)
        driver = webdriver.Chrome(options=options)
        driver.maximize_window()
        return driver

    @classmethod
    def _create_remote_driver(cls, remote_url: str, headless: bool):
        options = cls._build_chrome_options(headless)
        driver = webdriver.Remote(command_executor=remote_url, options=options)
        try:
            driver.maximize_window()
        except Exception:
            pass
        return driver
