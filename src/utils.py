"""
utils.py

Pure utility functions for expense processing and calculations.

These functions are stateless helpers - they don't perform I/O, don't
maintain state, and don't have side effects. They're easy to test and
reason about. All functions accept Python data structures (lists, dicts)
and return simple results.

This separation keeps business logic independent from HTTP handlers (routes.py)
and persistence (storage.py).
"""

from typing import Any, Dict, List


def filter_by_category(expenses: List[Dict[str, Any]], category: str) -> List[Dict[str, Any]]:
    """
    Return only the expenses whose category matches (case-insensitive).

    Filtering is case-insensitive to improve usability - "Food", "food", and
    "FOOD" all match the same expenses.

    Args:
        expenses: The full list of expense dictionaries to search.
        category: The target category name (case-insensitive).

    Returns:
        A new list containing only the matching expenses, in original order.
        Returns empty list if no expenses match.

    Side Effects:
        None - this is a pure function.

    Example:
        >>> expenses = [
        ...     {"id": 1, "category": "Food", ...},
        ...     {"id": 2, "category": "Travel", ...},
        ...     {"id": 3, "category": "food", ...},  # lowercase
        ... ]
        >>> filter_by_category(expenses, "Food")
        [{"id": 1, "category": "Food", ...}, {"id": 3, "category": "food", ...}]
    """
    category_lower = category.lower()
    return [e for e in expenses if e["category"].lower() == category_lower]


def calculate_total(expenses: List[Dict[str, Any]]) -> float:
    """
    Calculate the sum of all expense amounts in a list.

    Rounds the result to 2 decimal places to avoid floating-point artifacts
    (e.g., 4500.00000000001 becomes 4500.0).

    Args:
        expenses: The list of expense dictionaries to sum.

    Returns:
        The sum of all amounts, rounded to 2 decimal places.
        Returns 0.0 if the list is empty.

    Side Effects:
        None - this is a pure function.

    Example:
        >>> expenses = [
        ...     {"amount": 10.50},
        ...     {"amount": 20.25},
        ...     {"amount": 14.80},
        ... ]
        >>> calculate_total(expenses)
        45.55
    """
    total = sum(e["amount"] for e in expenses)
    return round(total, 2)


def calculate_total_by_category(expenses: List[Dict[str, Any]], category: str) -> float:
    """
    Calculate the sum of expenses for a specific category.

    Combines filter_by_category() and calculate_total() to return the total
    amount spent in a particular category (matching case-insensitively).

    Args:
        expenses: The full list of expense dictionaries.
        category: The target category name (case-insensitive).

    Returns:
        The sum of amounts for matching expenses, rounded to 2 decimal places.
        Returns 0.0 if no expenses match the category or the list is empty.

    Side Effects:
        None - this is a pure function.

    Example:
        >>> expenses = [
        ...     {"amount": 10.50, "category": "Food"},
        ...     {"amount": 20.0, "category": "Food"},
        ...     {"amount": 5.0, "category": "Travel"},
        ... ]
        >>> calculate_total_by_category(expenses, "Food")
        30.5
    """
    matching = filter_by_category(expenses, category)
    return calculate_total(matching)


def find_expense_index(expenses: List[Dict[str, Any]], expense_id: int) -> int:
    """
    Find the list index of an expense by its ID.

    Returns the index (for modification/deletion) rather than the expense itself.
    This allows callers to both check existence and delete in one lookup:
      - if find_expense_index(...) == -1: not found
      - else: use returned index to pop from the list

    Args:
        expenses: The list of expense dictionaries to search.
        expense_id: The ID to find.

    Returns:
        The zero-based index of the matching expense, or -1 if not found.

    Side Effects:
        None - this is a pure function.

    Example:
        >>> expenses = [
        ...     {"id": 10, "title": "Groceries"},
        ...     {"id": 20, "title": "Gas"},
        ...     {"id": 30, "title": "Movie"},
        ... ]
        >>> find_expense_index(expenses, 20)
        1
        >>> find_expense_index(expenses, 999)
        -1
    """
    for index, expense in enumerate(expenses):
        if expense["id"] == expense_id:
            return index
    return -1
