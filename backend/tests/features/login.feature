Feature: Login functionality
  As a user
  I want to login to the system
  So that I can access my private data

  Scenario: Successful login
    Given a user with username "admin" and password "12345" exists
    When I send a login request with "admin" and "12345"
    Then I should receive a valid token
    And the response should contain the message "Login successful"

  Scenario: Login with wrong password
    Given a user with username "admin" and password "12345" exists
    When I send a login request with "admin" and "wrong_pass"
    Then the system should raise an error
    And the error message should be "Invalid username or password"

  Scenario: Login with unknown username
    Given a user with username "admin" and password "12345" exists
    When I send a login request with "ghost" and "12345"
    Then the system should raise an error
    And the error message should be "Invalid username or password"