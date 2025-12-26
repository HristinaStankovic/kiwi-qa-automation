
import pytest
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Page

from utils.config import Config
from pages.homepage import HomePage


def pytest_configure(config):
    config.addinivalue_line("markers", "basic_search: Basic search functionality tests")
    config.addinivalue_line("markers", "smoke: Smoke tests for quick validation")
    config.addinivalue_line("markers", "regression: Full regression test suite")
    config.addinivalue_line("markers", "slow: Tests that take longer to execute")
    config.addinivalue_line("markers", "T1: Test case T1")
    config.addinivalue_line("markers", "T2: Test case T2")
    config.addinivalue_line("markers", "T3: Test case T3")

    reports_dir = Path(Config.REPORT_DIR)
    reports_dir.mkdir(parents=True, exist_ok=True)


@pytest.fixture
def homepage(page: Page) -> HomePage:
    return HomePage(page)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        if Config.SCREENSHOT_ON_FAILURE:
            try:
                page = item.funcargs.get("page")
                if page:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    screenshot_path = f"{Config.REPORT_DIR}/failure_{item.name}_{timestamp}.png"
                    page.screenshot(path=screenshot_path, full_page=True)
                    print(f"\nScreenshot saved: {screenshot_path}")
            except Exception as e:
                print(f"Failed to capture screenshot: {e}")