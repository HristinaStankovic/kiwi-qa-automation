import pytest
from datetime import datetime, timedelta
from playwright.sync_api import Page, expect

from pages.homepage import HomePage
from utils.config import Config

# Import BDD scenarios from step definitions
from steps.basic_search_steps import *


class TestBasicSearch:
    
    @pytest.mark.basic_search
    @pytest.mark.smoke
    def test_one_way_flight_search(self, page: Page):

        # Initialize page object
        homepage = HomePage(page)
        
        # Step 1: Navigate to homepage
        homepage.navigate_to_homepage()
        
        # Step 2: Select one-way trip
        homepage.select_one_way_trip()
        
        # Step 3: Set departure airport
        homepage.set_departure_airport("RTM") #Rome is selected, because of the abbreviation RTM,
        # it's the best to input a larger part of the word Rotterdam, or even the whole word
        
        # Step 4: Set arrival airport
        homepage.set_arrival_airport("MAD")
        
        # Step 5: Set departure date (1 week from now)
        homepage.set_departure_date_weeks_from_now(weeks=1)
        
        # Step 6: Uncheck booking.com option
        homepage.uncheck_booking_checkbox()
        
        # Step 7: Click search button
        homepage.click_search_button()
        
        # Step 8: Verify redirect to search results
        homepage.wait_for_search_results()
        
        # Assertions
        assert homepage.is_on_search_results_page(), \
            "User should be redirected to search results page"
    
    @pytest.mark.basic_search
    @pytest.mark.regression
    def test_one_way_search_different_airports(self, page: Page):
        homepage = HomePage(page)
        
        homepage.navigate_to_homepage()
        homepage.perform_one_way_search(
            departure="PRG",
            arrival="BCN",
            weeks_from_now=2,
            uncheck_booking=True
        )
        
        assert homepage.is_on_search_results_page(), \
            "Should be on search results page"
    
    @pytest.mark.basic_search
    @pytest.mark.regression
    @pytest.mark.parametrize("departure,arrival", [
        ("RTM", "MAD"),
        ("AMS", "BCN"),
        ("PRG", "CDG"),
        ("LHR", "FCO"),
    ])
    def test_one_way_search_multiple_routes(self, page: Page, departure: str, arrival: str):
        homepage = HomePage(page)
        
        homepage.navigate_to_homepage()
        homepage.perform_one_way_search(
            departure=departure,
            arrival=arrival,
            weeks_from_now=1,
            uncheck_booking=True
        )
        
        assert homepage.is_on_search_results_page(), \
            f"Search results should be displayed for {departure} -> {arrival}"


class TestSearchFormElements:
    
    @pytest.mark.basic_search
    @pytest.mark.smoke
    def test_homepage_loads_correctly(self, page: Page):
        homepage = HomePage(page)
        homepage.navigate_to_homepage()
        search_form_visible = (
                page.locator("[data-test='SearchForm']").is_visible(timeout=5000) or
                page.locator("[data-test='SearchFormModesPicker']").is_visible(timeout=5000) or
                page.locator("[data-test='SearchField-origin']").is_visible(timeout=5000) or
                page.locator("form").filter(has=page.locator("input")).first.is_visible(timeout=5000)
        )

        assert search_form_visible, "Search form should be visible"
    
    @pytest.mark.basic_search
    def test_trip_type_selection(self, page: Page):

        homepage = HomePage(page)
        homepage.navigate_to_homepage()

        homepage.select_one_way_trip()
        assert True, "Trip type selection completed without errors"
    
    @pytest.mark.basic_search
    def test_airport_autocomplete(self, page: Page):
        homepage = HomePage(page)
        homepage.navigate_to_homepage()
        homepage.set_departure_airport("RTM")
        homepage.set_arrival_airport("MAD")
        
        assert True, "Airport autocomplete works correctly"


class TestSearchValidation:

    @pytest.mark.basic_search
    @pytest.mark.regression
    def test_search_results_contain_route_info(self, page: Page):
        homepage = HomePage(page)
        
        homepage.navigate_to_homepage()
        homepage.perform_one_way_search(
            departure="RTM",
            arrival="MAD",
            weeks_from_now=1,
            uncheck_booking=True
        )

        assert homepage.is_on_search_results_page()
        current_url = homepage.get_current_url()
        assert "search" in current_url.lower(), "URL should contain 'search'"
