@EPMCDMETST-82438
Feature: Search, filter and pagination on the task list
  As a user of the Task Manager
  I want to search, filter and page through tasks
  So that I can find tasks quickly when the list is long

  Background:
    Given the Task Manager is running at http://localhost:5000

  @FR-5
  Scenario: Search matches the title and the description
    Given a task whose title contains the word "needle"
    And a task whose description contains the word "needle"
    And a task that does not contain the word "needle"
    When I search for "needle"
    Then the title match is listed
    And the description match is listed
    And the unrelated task is not listed

  @FR-5
  Scenario: Status filter shows only tasks with that status
    Given a task with status "todo" and a task with status "done" share a search word
    When I search for the word and filter by status "done"
    Then only the "done" task is listed
    And the status filter shows "done"
    And the search box still contains the search word

  @FR-5
  Scenario: Empty state is shown when nothing matches
    When I search for a word that matches no task
    Then I see the empty state message
    And no task cards are shown

  @FR-5
  Scenario: Results are split into pages of 5 and I can move between them
    Given 7 tasks match my search
    When I search for them
    Then 5 task cards are shown
    And a link to page 2 is visible
    When I click "Next"
    Then 2 task cards are shown
    When I click "Previous"
    Then 5 task cards are shown

  @FR-5
  Scenario: Pagination keeps the search and filter
    Given 7 tasks with status "in_progress" match my search
    When I search for them with status filter "in_progress"
    And I go to page 2
    Then the URL contains "page=2", the search word and "status=in_progress"
    And the search box and the status filter still show my values

  @FR-5
  Scenario: No pagination controls when everything fits on one page
    Given a single task matches my search
    When I search for it
    Then the task is listed
    And no "Next" pagination control is shown
