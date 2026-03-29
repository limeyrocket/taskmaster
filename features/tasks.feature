Feature: Task Management

  Scenario: Create a task with priority
    Given no tasks exist
    When I create a task with title "Buy groceries" and priority "high"
    Then the task list contains "Buy groceries"
    And the task has priority "high"

  Scenario: Assign a category to a task
    Given a category "Personal" exists
    When I create a task with title "Call mum" assigned to "Personal"
    Then the task "Call mum" belongs to category "Personal"

  Scenario: Mark a task complete
    Given a task "Buy groceries" exists and is not done
    When I toggle its completion status
    Then the task is marked as done

  Scenario: Edit a task title
    Given a task "Buy groceries" exists
    When I update the title to "Buy groceries and milk"
    Then the task list contains "Buy groceries and milk"

  Scenario: Delete a task
    Given a task "Buy groceries" exists
    When I delete it
    Then the task list is empty

  Scenario: Filter tasks by category
    Given tasks exist in categories "Work" and "Personal"
    When I filter by category "Work"
    Then only "Work" tasks are shown

  Scenario: Filter tasks by priority
    Given tasks exist with priorities "high" and "low"
    When I filter by priority "high"
    Then only "high" priority tasks are shown

  Scenario: Sort tasks by priority
    Given tasks exist with priorities "low", "high", and "medium"
    When I sort by priority
    Then tasks appear in order "high", "medium", "low"
