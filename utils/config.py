import os
from dotenv import load_dotenv
load_dotenv()


class Config:
    
    # Base URL
    BASE_URL = os.getenv("BASE_URL", "https://www.kiwi.com/en/")
    
    # Browser settings
    BROWSER = os.getenv("BROWSER", "chromium")  # chromium, firefox, webkit
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    SLOW_MO = int(os.getenv("SLOW_MO", "0"))  # Milliseconds between actions
    
    # Timeouts (in milliseconds)
    DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
    NAVIGATION_TIMEOUT = int(os.getenv("NAVIGATION_TIMEOUT", "60000"))
    
    # Viewport settings
    VIEWPORT_WIDTH = int(os.getenv("VIEWPORT_WIDTH", "1920"))
    VIEWPORT_HEIGHT = int(os.getenv("VIEWPORT_HEIGHT", "1080"))
    
    # Test data
    DEFAULT_DEPARTURE_AIRPORT = "RTM"
    DEFAULT_ARRIVAL_AIRPORT = "MAD"
    
    # Report settings
    REPORT_DIR = os.getenv("REPORT_DIR", "reports")
    SCREENSHOT_ON_FAILURE = os.getenv("SCREENSHOT_ON_FAILURE", "true").lower() == "true"
    
    # Retry settings
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY = int(os.getenv("RETRY_DELAY", "1000"))  # Milliseconds


class Selectors:
    """
    CSS/XPath selectors.
    Centralized location for all selectors used in Page Objects.
    
    NOTE: Kiwi.com uses dynamic selectors that may change.
    Multiple selector strategies are provided for robustness.
    """

    COOKIE_POPUP = "[data-test='CookiesPopup'], #cookies-modal, .CookiesPopup"
    COOKIE_ACCEPT_BUTTON = "[data-test='CookiesPopup-Accept'], button:has-text('Accept'), [class*='cookie'] button:has-text('Accept')"

    TRIP_TYPE_BUTTON = "[data-test='SearchFormModesPicker-active-return'], [data-test='SearchFormModesPicker'], button:has-text('Return'), button:has-text('One-way')"

    ONE_WAY_OPTION = "[data-test='ModePopupOption-oneWay'], [data-test='SearchFormModesPicker-oneWay'], button:has-text('One-way'), div[role='button']:has-text('One-way')"
    ROUND_TRIP_OPTION = "[data-test='ModePopupOption-return'], [data-test='SearchFormModesPicker-return'], button:has-text('Return')"
    MULTI_CITY_OPTION = "[data-test='ModePopupOption-multicity'], button:has-text('Multi-city')"

    SEARCH_FORM = "[data-test='SearchForm'], form[class*='SearchForm'], .SearchForm"

    ORIGIN_INPUT = "[data-test='SearchField-origin'], [data-test='PlacePickerInputPlace-close'], input[placeholder*='From']"
    ORIGIN_FIELD = "[data-test='PlacePickerInput-origin'], [data-test='SearchField-origin']"
    ORIGIN_CLEAR = "[data-test='PlacePickerInputPlace-close'], [aria-label='Remove']"

    DESTINATION_INPUT = "[data-test='SearchField-destination'], [data-test='PlacePickerInputPlace'], input[placeholder*='To']"
    DESTINATION_FIELD = "[data-test='PlacePickerInput-destination'], [data-test='SearchField-destination']"
    
    # Place picker (autocomplete)
    PLACE_PICKER_INPUT = "[data-test='PlacePickerInput-field'], [data-test='SearchField-input'], input[data-test*='PlacePicker']"
    PLACE_PICKER_ROW = "[data-test='PlacePickerRow'], [data-test='PlacePickerRow-city'], [class*='PlacePickerRow']"
    PLACE_PICKER_FIRST = "[data-test='PlacePickerRow']:first-of-type"

    DATE_PICKER_DEPARTURE = "[data-test='SearchDateInput'], [data-test='SearchFieldDateInput'], button:has-text('Departure')"
    CALENDAR_CONTAINER = "[data-test='NewDatePickerOpen'], [data-test='DatePicker'], [class*='DatePicker']"
    CALENDAR_NEXT_MONTH = "[data-test='DatePickerMoveNextButton'], button[aria-label='Next month'], [class*='next']"
    CALENDAR_PREV_MONTH = "[data-test='DatePickerMovePrevButton'], button[aria-label='Previous month']"
    CALENDAR_DAY = "[data-test='DayDateTypography'], [data-test='CalendarDay'], td[role='gridcell']"
    DATE_DONE_BUTTON = "[data-test='SearchFormDoneButton'], button:has-text('Done'), button:has-text('Set date')"

    PASSENGERS_FIELD = "[data-test='PassengersField'], button:has-text('Passenger')"
    PASSENGERS_DONE = "[data-test='PassengersFieldFooter-done'], button:has-text('Done')"

    BOOKING_CHECKBOX = "[data-test='bookingCheckbox'], [class*='BookingCheckbox'], label:has-text('booking.com')"
    BOOKING_CHECKBOX_INPUT = "[data-test='bookingCheckbox'] input, input[name*='booking']"
    
    # Search button
    SEARCH_BUTTON = "[data-test='LandingSearchButton'], [data-test='SearchButton'], button:has-text('Search'), button:has-text('Explore'), a:has-text('Search')"
    
    # Search results page
    RESULT_CARD = "[data-test='ResultCardWrapper'], [data-test='ResultCard'], [class*='ResultCard']"
    RESULTS_LIST = "[data-test='ResultList'], [class*='ResultList']"
    NO_RESULTS = "[data-test='SearchNoResults'], [class*='NoResults']"
    
    # Modal/Popup handling
    CLOSE_MODAL = "[data-test='ModalCloseButton'], button[aria-label='Close'], [class*='close']"
    MODAL_OVERLAY = "[data-test='ModalOverlay'], [class*='Overlay']"


class URLs:
    
    HOME = "/"
    SEARCH_RESULTS = "/search/results"
    BOOKING = "/booking"
