import re
import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from playwright.sync_api import Page, expect

from pages.homepage import HomePage
from utils.config import Config

scenarios('../features/basic_search.feature')

@pytest.fixture
def homepage(page: Page) -> HomePage:

    return HomePage(page)


@given("I am a not logged in user")
def not_logged_in_user():
    pass


@given("As an not logged user navigate to homepage")
def navigate_to_homepage_default(homepage: HomePage):
    homepage.navigate_to_homepage()


@given(parsers.parse("As an not logged user navigate to homepage {url}"))
def navigate_to_homepage_with_url(homepage: HomePage, url: str):
    homepage.navigate_to_homepage()


@when("I select one-way trip type")
def select_one_way_trip(homepage: HomePage):
    homepage.select_one_way_trip()


@when("I select round-trip type")
def select_round_trip(homepage: HomePage):
    homepage.select_round_trip()


@when(parsers.parse("Set as departure airport {airport_code}"))
def set_departure_airport(homepage: HomePage, airport_code: str):
    homepage.set_departure_airport(airport_code)


@when(parsers.parse("Set the arrival Airport {airport_code}"))
def set_arrival_airport(homepage: HomePage, airport_code: str):
    homepage.set_arrival_airport(airport_code)


@when(parsers.parse("Set the departure time {weeks:d} week in the future starting current date"))
def set_departure_weeks_future(homepage: HomePage, weeks: int):
    homepage.set_departure_date_weeks_from_now(weeks)


@when(parsers.parse("Set the departure time {weeks:d} weeks in the future starting current date"))
def set_departure_weeks_future_plural(homepage: HomePage, weeks: int):
 homepage.set_departure_date_weeks_from_now(weeks)


@when("Uncheck the `Check accommodation with booking.com` option")
def uncheck_booking_checkbox(homepage: HomePage):
    homepage.uncheck_booking_checkbox()


@when("Check the `Check accommodation with booking.com` option")
def check_booking_checkbox(homepage: HomePage):
    homepage.check_booking_checkbox()


@when("Click the search button")
def click_search_button(homepage: HomePage):
    homepage.click_search_button()

@then("I am redirected to search results page")
def verify_search_results_page(homepage: HomePage):
    homepage.wait_for_search_results()
    assert homepage.is_on_search_results_page(), "Not on search results page"


@then("Search results are displayed")
def verify_search_results_displayed(homepage: HomePage):
    assert homepage.has_search_results() or homepage.is_on_search_results_page(), \
        "Search results are not displayed"


@then(parsers.parse("At least {count:d} results are displayed"))
def verify_minimum_results(homepage: HomePage, count: int):

    actual_count = homepage.get_results_count()
    assert actual_count >= count, f"Expected at least {count} results, got {actual_count}"


@then("The page URL contains 'search'")
def verify_url_contains_search(homepage: HomePage):
    homepage.assert_url_contains("search")
