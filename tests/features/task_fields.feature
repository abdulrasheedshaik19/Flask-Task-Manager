@EPMCDMETST-82437
Feature: Task status, priority and due date
  As a user of the Task Manager
  I want to record status, priority and due date on each task
  So that I can see how important a task is and when it is due

  Background:
    Given the Task Manager is running at http://localhost:5000

  @FR-4
  Scenario: A new task gets default status and priority
    When I add a task with only a title and description
    Then the task shows status "todo"
    And the task shows priority "medium"
    And the task shows no due date

  @FR-4
  Scenario: Status, priority and due date are saved with a new task
    When I add a task with status "in_progress", priority "high" and due date "2030-01-15"
    Then the task shows status "in_progress"
    And the task shows priority "high"
    And the task shows due date "2030-01-15"

  @FR-4
  Scenario: Editing a task prefills the form and saves the new values
    Given a task exists with status "todo", priority "low" and due date "2030-02-01"
    When I open the edit form for the task
    Then the form shows the current title, status, priority and due date
    When I change status to "done", priority to "high" and due date to "2030-03-09"
    And I save the task
    Then I see the message "Task has been edited"
    And the task shows status "done", priority "high" and due date "2030-03-09"

  Scenario: A title longer than 100 characters is rejected
    Given I am on the add task page
    And the title field allows at most 100 characters
    When I submit a title of 101 characters with the browser limit removed
    Then I see a validation error under the title field
    And I stay on the add task page
