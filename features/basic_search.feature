@basic_search
Feature: Basic search form

    Background:
        Given I am a not logged in user

    @basic_search @smoke @T1
    Scenario: T1 - One way flight search
        Given As an not logged user navigate to homepage
        When I select one-way trip type
        And Set as departure airport RTM
        And Set the arrival Airport MAD
        And Set the departure time 1 week in the future starting current date
        And Uncheck the `Check accommodation with booking.com` option
        And Click the search button
        Then I am redirected to search results page

    @basic_search @regression @T2
    Scenario: T2 - One way flight search with different airports
        Given As an not logged user navigate to homepage
        When I select one-way trip type
        And Set as departure airport PRG
        And Set the arrival Airport BCN
        And Set the departure time 2 weeks in the future starting current date
        And Uncheck the `Check accommodation with booking.com` option
        And Click the search button
        Then I am redirected to search results page
        And Search results are displayed

    @basic_search @regression @T3
    Scenario Outline: T3 - One way flight search with multiple destinations
        Given As an not logged user navigate to homepage
        When I select one-way trip type
        And Set as departure airport <departure>
        And Set the arrival Airport <arrival>
        And Set the departure time 1 week in the future starting current date
        And Uncheck the `Check accommodation with booking.com` option
        And Click the search button
        Then I am redirected to search results page

        Examples:
            | departure | arrival |
            | RTD       | MAD     |
            | AMS       | BCN     |
            | PRG       | CDG     |
