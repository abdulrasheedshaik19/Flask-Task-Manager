@EPMCDMETST-82436
Feature: Hardening and bug fixes
  As a user of the Task Manager
  I want clear messages and a safe delete flow
  So that mistakes do not cause server errors or accidental data loss

  Background:
    Given the Task Manager is running at http://localhost:5000

  Scenario: Add a task and see it listed
    When I add a task with a unique title
    Then I see the message "Task added to the database"
    And the task appears in the task list

  @FR-2
  Scenario: Adding a duplicate title shows a friendly message
    Given a task with a unique title exists
    When I add another task with the same title
    Then I see the message "Title already exists. Please choose another."
    And the title field still contains the title I entered

  @FR-2
  Scenario: Editing a task to an existing title shows a friendly message
    Given two tasks exist with different titles
    When I edit the second task and change its title to the title of the first task
    Then I see the message "Title already exists. Please choose another."

  @FR-3
  Scenario: Delete page asks for confirmation and only a confirmed POST deletes the task
    Given a task with a unique title exists
    When I click delete on the task
    Then I am on the "/delete/<id>" confirmation page showing the task title
    And the task still exists in the task list
    When I confirm the deletion
    Then I see the message "Task has been deleted"
    And the task no longer appears in the task list

  @FR-3
  Scenario: Cancelling the delete keeps the task
    Given a task with a unique title exists
    When I click delete on the task
    And I cancel the deletion
    Then the task still exists in the task list

  @FR-3
  Scenario: Deleting an unknown task shows a message
    When I open "/delete/999999"
    Then I see the message "Task not found"
