"""
models.py

Pydantic models for request/response validation and serialization.

Models defined:
  - ExpenseCreate: Request schema for creating a new expense (no id).
  - Expense: Full response schema including server-generated id.

All fields are validated with sensible defaults and example values
for Swagger documentation.
"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExpenseCreate(BaseModel):
    """
    Schema for incoming data when a client creates a new expense.

    Attributes:
        title: Short description of the expense (1-255 characters).
        amount: Amount spent in any currency (must be > 0).
        category: Category classification (1-50 characters).
        date: Transaction date in YYYY-MM-DD format.

    Example:
        {
            "title": "Grocery shopping at Whole Foods",
            "amount": 45.99,
            "category": "Food",
            "date": "2024-06-15"
        }
    """

    title: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=255,
            description="Short description of the expense",
            examples=["Groceries", "Gas", "Movie tickets"],
        ),
    ]

    amount: Annotated[
        float,
        Field(
            ...,
            gt=0,
            description="Amount spent (must be greater than 0)",
            examples=[45.99, 150.0, 1500.50],
        ),
    ]

    category: Annotated[
        str,
        Field(
            ...,
            min_length=1,
            max_length=50,
            description="Expense category classification",
            examples=["Food", "Travel", "Entertainment", "Utilities"],
        ),
    ]

    date: Annotated[
        str,
        Field(
            ...,
            description="Date of the expense in YYYY-MM-DD format",
            examples=["2024-06-15", "2024-01-01"],
            pattern=r"^\d{4}-\d{2}-\d{2}$",
        ),
    ]

    @field_validator("title")
    @classmethod
    def title_cannot_be_empty_or_whitespace(cls, value: str) -> str:
        """
        Validate that title is not empty or only whitespace.

        Args:
            value: The title string to validate.

        Returns:
            The trimmed, validated title.

        Raises:
            ValueError: If the title is empty or contains only whitespace.
        """
        if not value or not value.strip():
            raise ValueError("title cannot be empty or contain only whitespace")
        return value.strip()

    @field_validator("category")
    @classmethod
    def category_cannot_be_empty_or_whitespace(cls, value: str) -> str:
        """
        Validate that category is not empty or only whitespace.

        Args:
            value: The category string to validate.

        Returns:
            The trimmed, validated category.

        Raises:
            ValueError: If the category is empty or contains only whitespace.
        """
        if not value or not value.strip():
            raise ValueError("category cannot be empty or contain only whitespace")
        return value.strip()

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, value: float) -> float:
        """
        Validate that amount is strictly positive.

        Args:
            value: The amount to validate.

        Returns:
            The validated amount.

        Raises:
            ValueError: If amount is not greater than zero.
        """
        if value <= 0:
            raise ValueError("amount must be greater than 0")
        return value

    @field_validator("date")
    @classmethod
    def date_must_be_valid_format(cls, value: str) -> str:
        """
        Validate that date is in YYYY-MM-DD format and represents a real calendar date.

        Args:
            value: The date string to validate.

        Returns:
            The validated date string.

        Raises:
            ValueError: If the date is not in YYYY-MM-DD format or is an invalid date.

        Example:
            Valid:   "2024-06-15"
            Invalid: "15-06-2024", "2024-13-40", "not-a-date"
        """
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError("date must be in YYYY-MM-DD format (e.g. 2024-06-15)")
        return value

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Grocery shopping",
                "amount": 45.99,
                "category": "Food",
                "date": "2024-06-15",
            }
        }
    )


class Expense(ExpenseCreate):
    """
    Full expense object returned by the API, including its server-generated id.

    This model extends ExpenseCreate and adds the unique identifier assigned
    by the server when the expense is created.

    Attributes:
        id: Unique integer identifier assigned by the server.
        title: Short description of the expense.
        amount: Amount spent.
        category: Expense category.
        date: Transaction date in YYYY-MM-DD format.

    Example:
        {
            "id": 1,
            "title": "Grocery shopping",
            "amount": 45.99,
            "category": "Food",
            "date": "2024-06-15"
        }
    """

    id: Annotated[
        int,
        Field(
            ...,
            ge=1,
            description="Unique integer identifier of the expense",
            examples=[1, 42, 999],
        ),
    ]

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "Grocery shopping",
                "amount": 45.99,
                "category": "Food",
                "date": "2024-06-15",
            }
        }
    )
