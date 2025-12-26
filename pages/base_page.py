import logging
from typing import Optional
from playwright.sync_api import Page, Locator, expect

from utils.config import Config

logger = logging.getLogger(__name__)


class BasePage:
    
    def __init__(self, page: Page):
        self.page = page
        self.timeout = Config.DEFAULT_TIMEOUT
        
    def navigate(self, url: str) -> None:
        logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until="domcontentloaded", timeout=Config.NAVIGATION_TIMEOUT)
        
    def get_element(self, selector: str, timeout: Optional[int] = None) -> Locator:
        return self.page.locator(selector).first
    
    def get_elements(self, selector: str) -> Locator:
        return self.page.locator(selector)
    
    def click(self, selector: str, timeout: Optional[int] = None) -> None:
        timeout = timeout or self.timeout
        logger.info(f"Clicking element: {selector}")
        self.page.locator(selector).first.click(timeout=timeout)
        
    def click_if_visible(self, selector: str, timeout: int = 3000) -> bool:
        try:
            element = self.page.locator(selector).first
            element.wait_for(state="visible", timeout=timeout)
            element.click()
            logger.info(f"Clicked optional element: {selector}")
            return True
        except Exception:
            logger.debug(f"Optional element not visible: {selector}")
            return False
        
    def fill(self, selector: str, text: str, clear_first: bool = True) -> None:
        logger.info(f"Filling '{text}' into: {selector}")
        element = self.page.locator(selector).first
        if clear_first:
            element.clear()
        element.fill(text)
        
    def type_text(self, selector: str, text: str, delay: int = 50) -> None:
        logger.info(f"Typing '{text}' into: {selector}")
        element = self.page.locator(selector).first
        element.type(text, delay=delay)
        
    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).first.text_content() or ""
    
    def is_visible(self, selector: str, timeout: int = 5000) -> bool:
        try:
            self.page.locator(selector).first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False
        
    def is_checked(self, selector: str) -> bool:
        return self.page.locator(selector).first.is_checked()
    
    def wait_for_element(self, selector: str, state: str = "visible", timeout: Optional[int] = None) -> None:
        timeout = timeout or self.timeout
        logger.info(f"Waiting for element {selector} to be {state}")
        self.page.locator(selector).first.wait_for(state=state, timeout=timeout)
        
    def wait_for_navigation(self, url_pattern: Optional[str] = None, timeout: Optional[int] = None) -> None:

        timeout = timeout or Config.NAVIGATION_TIMEOUT
        if url_pattern:
            self.page.wait_for_url(url_pattern, timeout=timeout)
        else:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
            
    def wait_for_load_state(self, state: str = "networkidle") -> None:

        self.page.wait_for_load_state(state)
        
    def scroll_to_element(self, selector: str) -> None:

        self.page.locator(selector).first.scroll_into_view_if_needed()
        
    def hover(self, selector: str) -> None:

        self.page.locator(selector).first.hover()
        
    def press_key(self, key: str) -> None:

        self.page.keyboard.press(key)
        
    def take_screenshot(self, name: str) -> bytes:

        path = f"{Config.REPORT_DIR}/{name}.png"
        logger.info(f"Taking screenshot: {path}")
        return self.page.screenshot(path=path, full_page=True)
    
    def get_current_url(self) -> str:

        return self.page.url
    
    def assert_url_contains(self, text: str) -> None:

        expect(self.page).to_have_url(f"*{text}*")
        
    def wait_and_click(self, selector: str, wait_time: int = 1000) -> None:

        self.page.wait_for_timeout(wait_time)
        self.click(selector)
