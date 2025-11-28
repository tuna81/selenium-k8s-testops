import pytest

from src.utils.config import config
from src.utils.driver_factory import DriverFactory


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--headless",
        action="store_const",
        const=True,
        default=None,
        help="Run browser in headless mode (overrides HEADLESS env).",
    )
    parser.addoption(
        "--headed",
        action="store_const",
        const=False,
        default=None,
        help="Force headed mode (overrides HEADLESS env).",
    )


@pytest.fixture(scope="session")
def headless_mode(pytestconfig) -> bool:
    headless_flag = pytestconfig.getoption("--headless")
    headed_flag = pytestconfig.getoption("--headed")
    if headless_flag is not None and headed_flag is not None:
        raise pytest.UsageError("Use only one of --headless or --headed.")
    if headed_flag is not None:
        return headed_flag
    if headless_flag is not None:
        return headless_flag
    return config.headless


@pytest.fixture(scope="session")
def wait_timeout() -> int:
    return config.wait_timeout


@pytest.fixture(scope="session")
def base_url() -> str:
    return config.base_url


@pytest.fixture(scope="function")
def driver(headless_mode: bool):
    driver = DriverFactory.create_driver(headless=headless_mode)
    yield driver
    driver.quit()
