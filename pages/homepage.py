import logging
from datetime import datetime, timedelta
from typing import Optional
from playwright.sync_api import Page, expect, TimeoutError as PlaywrightTimeoutError

from pages.base_page import BasePage
from utils.config import Config, Selectors

logger = logging.getLogger(__name__)


class HomePage(BasePage):
    
    def __init__(self, page: Page):

        super().__init__(page)
        self.url = Config.BASE_URL
        
    def navigate_to_homepage(self) -> "HomePage":

        logger.info("Navigating to Kiwi.com homepage")
        self.navigate(self.url)
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)  # Wait for dynamic content
        self.handle_cookie_consent()
        self.close_any_popups()
        return self
    
    def handle_cookie_consent(self) -> None:

        logger.info("Checking for cookie consent popup")
        try:

            selectors = [
                "[data-test='CookiesPopup-Accept']",
                "button:has-text('Accept')",
                "button:has-text('Accept all')",
                "[class*='cookie'] button",
            ]
            
            for selector in selectors:
                try:
                    button = self.page.locator(selector).first
                    if button.is_visible(timeout=2000):
                        button.click()
                        logger.info(f"Cookie consent accepted using: {selector}")
                        self.page.wait_for_timeout(500)
                        return
                except Exception:
                    continue
                    
            logger.debug("No cookie consent popup found")
        except Exception as e:
            logger.debug(f"Cookie consent handling: {e}")
    
    def close_any_popups(self) -> None:

        try:
            close_selectors = [
                "[data-test='ModalCloseButton']",
                "button[aria-label='Close']",
                "[class*='Modal'] button[class*='close']",

                "[data-test='DestinationPickerCloseButton']",
                "[class*='DestinationPicker'] button[class*='close']",
                "div[class*='Modal'] svg[class*='close']",

                "button:has(svg[class*='close'])",
                "[role='dialog'] button:first-of-type",
            ]
            
            for selector in close_selectors:
                try:
                    close_btn = self.page.locator(selector).first
                    if close_btn.is_visible(timeout=1000):
                        close_btn.click()
                        logger.info(f"Closed popup using: {selector}")
                        self.page.wait_for_timeout(300)
                        return
                except Exception:
                    continue
            

            try:
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(300)
                logger.info("Pressed Escape to close popup")
            except Exception:
                pass
                
        except Exception as e:
            logger.debug(f"Popup handling: {e}")
            
    def _click_first_visible(self, selectors: list, timeout: int = 5000) -> bool:

        for selector in selectors:
            try:
                element = self.page.locator(selector).first
                if element.is_visible(timeout=timeout):
                    element.click()
                    logger.info(f"Clicked element: {selector}")
                    return True
            except Exception:
                continue
        return False

    
    def select_one_way_trip(self) -> "HomePage":

        logger.info("Selecting one-way trip type")

        trip_type_selectors = [
            "[data-test='SearchFormModesPicker-active-return']",
            "[data-test='SearchFormModesPicker']",
            "button:has-text('Return')",
            "button:has-text('Round trip')",
            "[class*='TripType'] button",
            "div:has-text('Return'):near(input)",
        ]
        
        clicked = self._click_first_visible(trip_type_selectors, timeout=5000)
        if not clicked:
            logger.warning("Could not find trip type button, trying alternative approach")

            self.page.get_by_text("Return", exact=False).first.click()
        
        self.page.wait_for_timeout(500)
        

        one_way_selectors = [
            "[data-test='ModePopupOption-oneWay']",
            "[data-test='SearchFormModesPicker-oneWay']",
            "button:has-text('One-way')",
            "div[role='button']:has-text('One-way')",
            "span:has-text('One-way')",
        ]
        
        clicked = self._click_first_visible(one_way_selectors, timeout=5000)
        if not clicked:
            logger.warning("Could not find one-way option, trying by text")
            self.page.get_by_text("One-way", exact=False).first.click()
        
        self.page.wait_for_timeout(500)
        logger.info("One-way trip type selected")
        return self
    
    def select_round_trip(self) -> "HomePage":

        logger.info("Selecting round trip type")

        
        trip_type_selectors = [
            "[data-test='SearchFormModesPicker']",
            "button:has-text('One-way')",
        ]
        
        self._click_first_visible(trip_type_selectors, timeout=3000)
        self.page.wait_for_timeout(300)
        
        round_trip_selectors = [
            "[data-test='ModePopupOption-return']",
            "button:has-text('Return')",
            "button:has-text('Round trip')",
        ]
        
        self._click_first_visible(round_trip_selectors, timeout=3000)
        self.page.wait_for_timeout(500)
        return self

    
    def _clear_origin_field(self) -> None:

        try:
            clear_selectors = [
                "[data-test='PlacePickerInputPlace-close']",
                "[aria-label='Remove']",
                "[class*='PlacePicker'] [class*='close']",
                "[class*='origin'] button[class*='close']",
            ]
            
            for selector in clear_selectors:
                try:
                    clear_btn = self.page.locator(selector).first
                    if clear_btn.is_visible(timeout=1000):
                        clear_btn.click()
                        logger.info("Cleared origin field")
                        self.page.wait_for_timeout(300)
                        return
                except Exception:
                    continue
        except Exception as e:
            logger.debug(f"No origin to clear: {e}")
    
    def set_departure_airport(self, airport_code: str) -> "HomePage":

        logger.info(f"Setting departure airport: {airport_code}")
        

        self._clear_origin_field()
        self.page.wait_for_timeout(500)

        origin_selectors = [
            "[data-test='SearchField-origin']",
            "[data-test='PlacePickerInput-origin']",
            "input[placeholder*='From']",
            "[class*='origin'] input",
        ]
        
        clicked = self._click_first_visible(origin_selectors, timeout=5000)
        if not clicked:
            self.page.get_by_placeholder("From").first.click()
        
        self.page.wait_for_timeout(500)
        

        input_field = self.page.locator("[data-test='PlacePickerInput-field']").first
        if input_field.is_visible(timeout=3000):
            input_field.fill("")  # Clear first
            input_field.type(airport_code, delay=150)
        else:
            self.page.keyboard.type(airport_code, delay=150)
        

        self.page.wait_for_timeout(2000)
        

        suggestion_selectors = [
            f"[data-test='PlacePickerRow']:has-text('{airport_code}')",
            "[data-test='PlacePickerRow-city']",
            "[data-test='PlacePickerRow']",
        ]
        
        for selector in suggestion_selectors:
            try:
                suggestion = self.page.locator(selector).first
                if suggestion.is_visible(timeout=2000):
                    suggestion.click()
                    logger.info(f"Selected departure: {selector}")
                    break
            except Exception:
                continue
        

        self.page.wait_for_timeout(1000)
        

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        
        logger.info(f"Departure airport set to: {airport_code}")
        return self
    
    def set_arrival_airport(self, airport_code: str) -> "HomePage":

        logger.info(f"Setting arrival airport: {airport_code}")
        

        self.page.wait_for_timeout(500)
        

        destination_selectors = [
            "[data-test='SearchField-destination']",
            "[data-test='PlacePickerInput-destination']",
            "input[placeholder*='To']",
            "input[placeholder*='City, airport']",
        ]
        
        clicked = self._click_first_visible(destination_selectors, timeout=5000)
        if not clicked:
            self.page.get_by_placeholder("To").first.click()
        
        self.page.wait_for_timeout(500)
        

        input_field = self.page.locator("[data-test='PlacePickerInput-field']").first
        if input_field.is_visible(timeout=3000):
            input_field.fill("")  # Clear first
            input_field.type(airport_code, delay=150)
        else:
            self.page.keyboard.type(airport_code, delay=150)
        

        self.page.wait_for_timeout(2000)
        

        suggestion_selectors = [
            f"[data-test='PlacePickerRow']:has-text('{airport_code}')",
            "[data-test='PlacePickerRow-city']",
            "[data-test='PlacePickerRow']",
        ]
        
        for selector in suggestion_selectors:
            try:
                suggestion = self.page.locator(selector).first
                if suggestion.is_visible(timeout=2000):
                    suggestion.click()
                    logger.info(f"Selected destination: {selector}")
                    break
            except Exception:
                continue
        

        self.page.wait_for_timeout(1000)
        

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        
        logger.info(f"Arrival airport set to: {airport_code}")
        return self

    
    def set_departure_date(self, date: datetime) -> "HomePage":

        logger.info(f"Setting departure date: {date.strftime('%Y-%m-%d')}")
        

        date_selectors = [
            "[data-test='SearchDateInput']",
            "[data-test='SearchFieldDateInput']",
            "button:has-text('Departure')",
            "[class*='DateInput']",
        ]
        
        self._click_first_visible(date_selectors, timeout=5000)
        self.page.wait_for_timeout(1000)
        

        self._navigate_to_month(date)
        

        day = date.day
        

        day_clicked = False
        day_selectors = [
            f"[data-test='DayDateTypography']:has-text('{day}')",
            f"[data-test='CalendarDay']:has-text('{day}')",
            f"td[role='gridcell']:has-text('{day}')",
            f"button:has-text('{day}')",
        ]
        
        for selector in day_selectors:
            try:
                days = self.page.locator(selector)
                for i in range(days.count()):
                    day_element = days.nth(i)
                    if day_element.is_visible(timeout=1000):
                        # Check if it's not disabled
                        if not day_element.is_disabled():
                            day_element.click()
                            day_clicked = True
                            break
                if day_clicked:
                    break
            except Exception:
                continue
        
        self.page.wait_for_timeout(500)
        

        done_selectors = [
            "[data-test='SearchFormDoneButton']",
            "button:has-text('Done')",
            "button:has-text('Set date')",
            "button:has-text('Set dates')",
        ]
        
        self._click_first_visible(done_selectors, timeout=2000)
        
        logger.info(f"Departure date set to: {date.strftime('%Y-%m-%d')}")
        return self
    
    def set_departure_date_weeks_from_now(self, weeks: int = 1) -> "HomePage":

        future_date = datetime.now() + timedelta(weeks=weeks)
        return self.set_departure_date(future_date)
    
    def _navigate_to_month(self, target_date: datetime) -> None:

        current_date = datetime.now()
        months_diff = (target_date.year - current_date.year) * 12 + (target_date.month - current_date.month)
        
        next_selectors = [
            "[data-test='DatePickerMoveNextButton']",
            "button[aria-label='Next month']",
            "[class*='next']",
            "button:has-text('›')",
        ]
        
        for _ in range(max(0, months_diff)):
            self._click_first_visible(next_selectors, timeout=2000)
            self.page.wait_for_timeout(300)

    
    def uncheck_booking_checkbox(self) -> "HomePage":

        logger.info("Attempting to uncheck booking.com checkbox")
        
        try:
            checkbox_selectors = [
                "[data-test='bookingCheckbox']",
                "label:has-text('booking.com')",
                "[class*='BookingCheckbox']",
                "input[name*='booking']",
            ]
            
            for selector in checkbox_selectors:
                try:
                    checkbox = self.page.locator(selector).first
                    if checkbox.is_visible(timeout=2000):
                        # Check if it's a label or the input itself
                        checkbox_input = checkbox.locator("input").first if checkbox.locator("input").count() > 0 else checkbox
                        
                        try:
                            if checkbox_input.is_checked():
                                checkbox.click()
                                logger.info("Booking.com checkbox unchecked")
                        except Exception:
                            # If we can't check the state, just click it
                            checkbox.click()
                            logger.info("Clicked booking.com checkbox")
                        return self
                except Exception:
                    continue
                    
            logger.info("Booking.com checkbox not found or not visible - skipping")
        except Exception as e:
            logger.warning(f"Could not interact with booking checkbox: {e}")
            
        return self

    
    def click_search_button(self) -> None:

        logger.info("Clicking search button")
        

        self.close_any_popups()
        self.page.wait_for_timeout(500)
        
        search_selectors = [
            "[data-test='LandingSearchButton']",
            "[data-test='SearchButton']",
            "button:has-text('Search')",
            "button:has-text('Explore')",
            "a:has-text('Search')",
            "[class*='SearchButton']",
        ]
        
        clicked = self._click_first_visible(search_selectors, timeout=5000)
        
        if not clicked:

            self.page.get_by_role("button", name="Search").first.click()
        
        logger.info("Search button clicked")
    
    def wait_for_search_results(self, timeout: int = 60000) -> None:

        logger.info("Waiting for search results page")
        

        try:

            self.page.wait_for_url("**/search/**", timeout=15000)
            logger.info(f"URL changed to search page: {self.page.url}")
        except PlaywrightTimeoutError:
            logger.info("URL didn't change to /search/, trying alternative detection...")

            current_url = self.page.url.lower()
            if any(pattern in current_url for pattern in ['search', 'results', 'flights']):
                logger.info(f"Found search-related URL: {self.page.url}")
            else:
                try:
                    result_selectors = [
                        "[data-test='ResultCardWrapper']",
                        "[data-test='ResultCard']",
                        "[class*='ResultCard']",
                        "[data-test='SearchResultList']",
                        "[class*='SearchResult']",
                    ]
                    
                    for selector in result_selectors:
                        try:
                            self.page.wait_for_selector(selector, timeout=10000, state="visible")
                            logger.info(f"Found results using selector: {selector}")
                            break
                        except Exception:
                            continue
                except Exception as e:
                    logger.warning(f"Could not find result elements: {e}")
        

        self.page.wait_for_timeout(3000)
        
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:
            pass
        
        logger.info(f"Search completed. Current URL: {self.page.url}")
    
    def search_flights(self) -> None:

        self.click_search_button()
        self.wait_for_search_results()
        

    def is_on_search_results_page(self) -> bool:

        current_url = self.page.url.lower()
        

        url_patterns = ['/search', '/results', '/flights', 'outbounddate=', 'destination=', 'origin=']
        if any(pattern in current_url for pattern in url_patterns):
            logger.info(f"Detected search URL pattern in: {current_url}")
            return True
        

        result_selectors = [
            "[data-test='ResultCardWrapper']",
            "[data-test='ResultCard']",
            "[class*='ResultCard']",
        ]
        
        for selector in result_selectors:
            try:
                if self.page.locator(selector).first.is_visible(timeout=2000):
                    return True
            except Exception:
                continue
        
        return False
    
    def has_search_results(self) -> bool:

        result_selectors = [
            "[data-test='ResultCardWrapper']",
            "[data-test='ResultCard']",
            "[class*='ResultCard']",
        ]
        
        for selector in result_selectors:
            if self.is_visible(selector, timeout=3000):
                return True
        return False
    
    def get_results_count(self) -> int:

        result_selectors = [
            "[data-test='ResultCardWrapper']",
            "[data-test='ResultCard']",
        ]
        
        for selector in result_selectors:
            count = self.page.locator(selector).count()
            if count > 0:
                return count
        return 0
    

    
    def perform_one_way_search(
        self,
        departure: str,
        arrival: str,
        weeks_from_now: int = 1,
        uncheck_booking: bool = True
    ) -> None:

        logger.info(f"Performing one-way search: {departure} -> {arrival}")
        
        self.select_one_way_trip()
        self.set_departure_airport(departure)
        self.set_arrival_airport(arrival)
        self.set_departure_date_weeks_from_now(weeks_from_now)
        
        if uncheck_booking:
            self.uncheck_booking_checkbox()
            
        self.search_flights()
