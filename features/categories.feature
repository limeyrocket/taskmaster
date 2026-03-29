Feature: Category Management

  Scenario: Create a category
    Given no categories exist
    When I create a category named "Work"
    Then the category list contains "Work"

  Scenario: Prevent duplicate category names
    Given a category "Work" exists
    When I create another category named "Work"
    Then a validation error is raised

  Scenario: Delete a category
    Given a category "Work" exists with no tasks
    When I delete it
    Then the category list is empty

  Scenario: Category name is required
    Given no categories exist
    When I create a category with an empty name
    Then a validation error is raised
