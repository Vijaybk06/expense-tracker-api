"""
routes.py

All API endpoints for the Expense Tracker.

Each route is fully documented for Swagger/OpenAPI with:
  - Summary and description
  - Request/response examples
  - Proper status codes
  - Error scenarios
  - Response models

Endpoint pattern:
  1. Load data from storage
  2. Perform requested operation
  3. Save data if changed
  4. Log the action
  5. Return appropriate HTTP response
"""

from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException

from src.config import MSG_EXPENSE_DELETED
from src.logger import get_logger
from src.models import Expense, ExpenseCreate
from src.storage import generate_next_id, load_expenses, save_expenses
from src.utils import (
    calculate_total,
    calculate_total_by_category,
    filter_by_category,
    find_expense_index,
)

router = APIRouter(prefix="/expenses", tags=["Expenses"])
logger = get_logger(__name__)


@router.post(
    "",
    response_model=Expense,
    status_code=201,
    summary="Create a new expense",
    description=(
        "Add a new expense to the system. The server automatically assigns a unique "
        "integer `id`. All fields are validated: title and category cannot be empty, "
        "amount must be positive, and date must be in YYYY-MM-DD format."
    ),
    response_description="The newly created expense with its server-assigned id.",
    responses={
        201: {
            "description": "Expense created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "title": "Grocery shopping",
                        "amount": 45.99,
                        "category": "Food",
                        "date": "2024-06-15",
                    }
                }
            },
        },
        422: {
            "description": "Validation error - check field constraints",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Validation error",
                        "errors": [
                            {
                                "field": "amount",
                                "message": "Value error, amount must be greater than 0",
                            }
                        ],
                    }
                }
            },
        },
        500: {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "example": {"detail": "Failed to add expense: <error details>"}
                }
            },
        },
    },
)
def add_expense(expense: ExpenseCreate) -> Dict[str, Any]:
    """
    Create a new expense record.

    Args:
        expense: The expense data to create (validated by Pydantic).

    Returns:
        The created expense including its server-assigned id.

    Raises:
        HTTPException: 500 if the expense cannot be saved.
    """
    try:
        expenses = load_expenses()
        new_id = generate_next_id(expenses)

        new_expense = expense.model_dump()
        new_expense["id"] = new_id

        expenses.append(new_expense)
        save_expenses(expenses)

        logger.info(
            "Expense created: id=%d title=%r amount=%.2f category=%r date=%s",
            new_id,
            new_expense["title"],
            new_expense["amount"],
            new_expense["category"],
            new_expense["date"],
        )

        return new_expense
    except Exception as exc:
        logger.error("Failed to add expense: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to add expense")


@router.get(
    "",
    response_model=List[Expense],
    status_code=200,
    summary="Retrieve all expenses",
    description=(
        "Get a list of all stored expenses. Returns an empty list if no "
        "expenses exist. Results are not sorted or paginated."
    ),
    response_description="List of all expenses.",
    responses={
        200: {
            "description": "List of expenses",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "title": "Groceries",
                            "amount": 45.99,
                            "category": "Food",
                            "date": "2024-06-15",
                        },
                        {
                            "id": 2,
                            "title": "Gas",
                            "amount": 50.00,
                            "category": "Travel",
                            "date": "2024-06-15",
                        },
                    ]
                }
            },
        },
        500: {
            "description": "Internal server error",
        },
    },
)
def get_all_expenses() -> List[Dict[str, Any]]:
    """
    Retrieve every stored expense.

    Returns:
        List of all expense dictionaries. Empty list if none exist.

    Raises:
        HTTPException: 500 if expenses cannot be loaded.
    """
    try:
        expenses = load_expenses()
        logger.info("Retrieved all expenses (%d total)", len(expenses))
        return expenses
    except Exception as exc:
        logger.error("Failed to load expenses: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to load expenses")


@router.get(
    "/total",
    status_code=200,
    summary="Calculate total of all expenses",
    description=(
        "Compute the sum of the `amount` field across all stored expenses. "
        "Amounts are rounded to 2 decimal places."
    ),
    response_description="An object containing the overall total amount.",
    responses={
        200: {
            "description": "Total calculated successfully",
            "content": {
                "application/json": {
                    "example": {"total": 4500.00},
                    "schema": {
                        "type": "object",
                        "properties": {
                            "total": {
                                "type": "number",
                                "description": "Sum of all expense amounts",
                                "example": 4500.00,
                            }
                        },
                    },
                }
            },
        },
        500: {
            "description": "Internal server error",
        },
    },
)
def get_total_expenses() -> Dict[str, float]:
    """
    Calculate the sum of all expense amounts.

    Returns:
        Dictionary with 'total' key holding the summed amount (rounded to 2 decimals).

    Raises:
        HTTPException: 500 if total cannot be calculated.
    """
    try:
        expenses = load_expenses()
        total = calculate_total(expenses)
        logger.info("Calculated overall total: %.2f", total)
        return {"total": total}
    except Exception as exc:
        logger.error("Failed to calculate total: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to calculate total")


@router.get(
    "/total/{category}",
    status_code=200,
    summary="Calculate total for a category",
    description=(
        "Compute the sum of the `amount` field for all expenses in a specific category. "
        "Category matching is case-insensitive. Returns 0 if no expenses in the category."
    ),
    response_description="An object containing the category name and its total amount.",
    responses={
        200: {
            "description": "Category total calculated successfully",
            "content": {
                "application/json": {
                    "example": {"category": "Food", "total": 2500.00},
                }
            },
        },
        500: {
            "description": "Internal server error",
        },
    },
)
def get_total_by_category(category: str) -> Dict[str, Any]:
    """
    Calculate the total amount spent in a specific category.

    Args:
        category: The category to total (case-insensitive).

    Returns:
        Dictionary with 'category' and 'total' keys.

    Raises:
        HTTPException: 500 if total cannot be calculated.
    """
    try:
        expenses = load_expenses()
        total = calculate_total_by_category(expenses, category)
        logger.info("Calculated total for category=%r: %.2f", category, total)
        return {"category": category, "total": total}
    except Exception as exc:
        logger.error("Failed to calculate category total for %r: %s", category, exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to calculate category total")


@router.get(
    "/category/{category}",
    response_model=List[Expense],
    status_code=200,
    summary="Filter expenses by category",
    description=(
        "Retrieve all expenses belonging to a given category. "
        "Category matching is case-insensitive. Returns an empty list "
        "if no expenses match the category."
    ),
    response_description="List of expenses in the requested category.",
    responses={
        200: {
            "description": "Expenses filtered by category",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "title": "Groceries",
                            "amount": 45.99,
                            "category": "Food",
                            "date": "2024-06-15",
                        }
                    ]
                }
            },
        },
        500: {
            "description": "Internal server error",
        },
    },
)
def get_expenses_by_category(category: str) -> List[Dict[str, Any]]:
    """
    Retrieve expenses filtered by category (case-insensitive).

    Args:
        category: The category name to filter by.

    Returns:
        List of expenses matching the category. Empty list if no matches.

    Raises:
        HTTPException: 500 if expenses cannot be filtered.
    """
    try:
        expenses = load_expenses()
        matching = filter_by_category(expenses, category)
        logger.info("Filtered expenses by category=%r (%d match(es))", category, len(matching))
        return matching
    except Exception as exc:
        logger.error("Failed to filter by category %r: %s", category, exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to filter expenses")


@router.delete(
    "/{expense_id}",
    status_code=200,
    summary="Delete an expense by id",
    description=(
        "Delete a single expense identified by its integer `id`. "
        "Returns 404 if no expense with that id exists."
    ),
    response_description="Confirmation message with the deleted expense details.",
    responses={
        200: {
            "description": "Expense deleted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Expense deleted successfully",
                        "deleted_expense": {
                            "id": 1,
                            "title": "Groceries",
                            "amount": 45.99,
                            "category": "Food",
                            "date": "2024-06-15",
                        },
                    }
                }
            },
        },
        404: {
            "description": "Expense not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Expense with id 999 not found"}
                }
            },
        },
        500: {
            "description": "Internal server error",
        },
    },
)
def delete_expense(expense_id: int) -> Dict[str, Any]:
    """
    Delete an expense by its id.

    Args:
        expense_id: The integer id of the expense to delete.

    Returns:
        Dictionary with success message and the deleted expense data.

    Raises:
        HTTPException: 404 if no expense with the given id exists.
        HTTPException: 500 if the expense cannot be deleted.
    """
    try:
        expenses = load_expenses()
        index = find_expense_index(expenses, expense_id)

        if index == -1:
            logger.warning("Expense not found for deletion: id=%d", expense_id)
            raise HTTPException(status_code=404, detail=f"Expense with id {expense_id} not found")

        deleted_expense = expenses.pop(index)
        save_expenses(expenses)

        logger.info("Expense deleted: id=%d title=%r", expense_id, deleted_expense.get("title"))

        return {
            "message": MSG_EXPENSE_DELETED,
            "deleted_expense": deleted_expense,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to delete expense id=%d: %s", expense_id, exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to delete expense")
