"""
storage.py

Persistent storage layer - handles all file I/O for the expense system.

This module is the only place that directly reads/writes expenses.json.
Isolating file I/O here ensures:
  - Single point of change if storage format/location changes
  - Easier to test with mocked file paths
  - Cleaner separation of concerns (routes don't know about file I/O)
  - Consistent error handling for file system issues

Storage format: Simple JSON array of expense objects:
    [
        {
            "id": 1,
            "title": "Groceries",
            "amount": 45.99,
            "category": "Food",
            "date": "2024-06-15"
        },
        ...
    ]

Resilience:
  - Missing file: treated as empty list (will be created on first save)
  - Empty file: treated as empty list
  - Corrupted JSON: logged and treated as empty list (fail-safe)
  - Invalid structure (not a list): logged and treated as empty list
"""

import json
import os
from typing import Any, Dict, List

from src.config import DATA_FILE
from src.logger import get_logger

logger = get_logger(__name__)


def load_expenses() -> List[Dict[str, Any]]:
    """
    Load all expenses from the local JSON file.

    Handles multiple edge cases gracefully:
      1. File does not exist → returns empty list, logs WARNING
      2. File is empty (0 bytes) → returns empty list, logs WARNING
      3. File contains corrupted JSON → returns empty list, logs ERROR
      4. File contains valid JSON but not a list → returns empty list, logs ERROR
      5. File contains valid list → returns list, logs INFO with count

    This resilient approach ensures the API never crashes due to file issues.
    All errors are logged for debugging, but the system continues functioning.

    Returns:
        A list of expense dictionaries. Empty list if the file is missing,
        empty, corrupted, or contains invalid data structure.

    Side Effects:
        - Logs INFO, WARNING, or ERROR depending on the file state
        - Does not create the file if missing (creation happens on first save)
    """
    if not os.path.exists(DATA_FILE):
        logger.warning("JSON file missing at %s - returning empty list", DATA_FILE)
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()

            # Handle empty file (0 bytes after stripping)
            if not content:
                logger.warning("JSON file at %s is empty - returning empty list", DATA_FILE)
                return []

            # Parse the JSON
            data = json.loads(content)

            # Ensure it's a list (could be an object or other JSON type)
            if not isinstance(data, list):
                logger.error(
                    "JSON file at %s contains %s, not a list - returning empty list",
                    DATA_FILE,
                    type(data).__name__,
                )
                return []

            logger.info("JSON loaded successfully (%d expense(s)) from %s", len(data), DATA_FILE)
            return data

    except json.JSONDecodeError as exc:
        logger.error("JSON decode error while reading %s: %s", DATA_FILE, exc)
        return []
    except OSError as exc:
        logger.error("OS error while reading %s: %s", DATA_FILE, exc)
        return []
    except Exception as exc:
        logger.error("Unexpected error while reading %s: %s", DATA_FILE, exc, exc_info=True)
        return []


def save_expenses(expenses: List[Dict[str, Any]]) -> None:
    """
    Persist the expense list to the local JSON file.

    Writes the complete, updated expense list as a formatted JSON array.
    Creates the file if it doesn't exist; overwrites if it does.

    Args:
        expenses: The complete list of expense dictionaries to persist.
            Should be the entire current state (not incremental updates).

    Returns:
        None

    Raises:
        No exceptions - all errors are caught, logged, and re-raised as
        HTTPException 500 by the calling route handler.

    Side Effects:
        - Creates or overwrites expenses.json
        - Logs INFO on success or ERROR on failure
        - File is written with 2-space indentation for readability

    Example:
        >>> expenses = [
        ...     {"id": 1, "title": "Gas", "amount": 50, "category": "Travel", "date": "2024-06-15"}
        ... ]
        >>> save_expenses(expenses)
        # Writes formatted JSON to expenses.json and logs success
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(expenses, f, indent=2, ensure_ascii=False)
        logger.info("JSON saved successfully (%d expense(s)) to %s", len(expenses), DATA_FILE)
    except OSError as exc:
        logger.error("OS error while writing %s: %s", DATA_FILE, exc)
        raise
    except Exception as exc:
        logger.error("Unexpected error while writing %s: %s", DATA_FILE, exc, exc_info=True)
        raise


def generate_next_id(expenses: List[Dict[str, Any]]) -> int:
    """
    Generate the next unique integer ID for a new expense.

    Uses max(existing_ids) + 1 rather than len(expenses) + 1, which ensures
    that IDs remain unique even after expenses have been deleted. For example:
      - Add expense (id=1), add expense (id=2), delete expense with id=1
      - Next expense gets id=3 (not id=2, which would collide)

    Args:
        expenses: The current list of expense dictionaries. Used to find
            the highest existing ID.

    Returns:
        The next available ID (>= 1).

    Side Effects:
        None - this is a pure function with no side effects.

    Example:
        >>> expenses = [{"id": 1, ...}, {"id": 2, ...}]
        >>> generate_next_id(expenses)
        3

        >>> expenses = []
        >>> generate_next_id(expenses)
        1
    """
    if not expenses:
        return 1
    return max(expense["id"] for expense in expenses) + 1
