"""
test_api.py

Comprehensive pytest test suite for the Expense Tracker API.

Test organization:
  - Each test is isolated with its own temporary JSON file
  - All tests are independent and can run in any order
  - Tests cover happy paths, validation errors, edge cases, and error conditions
  - Real HTTP requests are made via TestClient (no mocking)

Test categories:
  1. Add Expense (CRUD - Create)
  2. View Expenses (CRUD - Read)
  3. Delete Expense (CRUD - Delete)
  4. Category Filtering
  5. Totals Calculation
  6. Validation & Error Handling
  7. File Handling (missing, empty, corrupted)
  8. Edge Cases
"""

import os
import tempfile

import pytest
from fastapi.testclient import TestClient

import src.config as config
import src.storage as storage
from src.main import app


@pytest.fixture
def client(monkeypatch):
    """
    Provide a TestClient backed by a temporary, isolated JSON file.

    Using monkeypatch to override DATA_FILE in both config and storage
    ensures every test starts from a clean slate and never touches the
    project's real expenses.json file.

    Yields:
        A TestClient instance connected to the FastAPI app.
    """
    tmp_dir = tempfile.mkdtemp()
    tmp_file = os.path.join(tmp_dir, "test_expenses.json")

    monkeypatch.setattr(config, "DATA_FILE", tmp_file)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_file)

    with TestClient(app) as test_client:
        yield test_client


def sample_expense(**overrides) -> dict:
    """
    Build a valid sample expense payload with optional field overrides.

    Args:
        **overrides: Optional field overrides (e.g., title="Custom Title")

    Returns:
        A valid expense dictionary ready to send to POST /expenses.

    Example:
        >>> sample_expense()
        {...base expense...}
        >>> sample_expense(amount=100, category="Travel")
        {...base expense with amount=100, category="Travel"...}
    """
    payload = {
        "title": "Groceries",
        "amount": 1500.0,
        "category": "Food",
        "date": "2024-06-15",
    }
    payload.update(overrides)
    return payload


# ============================================================================
# ADD EXPENSE (CRUD - Create)
# ============================================================================


def test_add_expense_success(client):
    """Test adding a valid expense returns 201 with correct data."""
    response = client.post("/expenses", json=sample_expense())
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Groceries"
    assert data["amount"] == 1500.0
    assert data["category"] == "Food"
    assert data["date"] == "2024-06-15"


def test_add_expense_generates_incrementing_ids(client):
    """Test that each new expense gets a unique, incrementing ID."""
    r1 = client.post("/expenses", json=sample_expense(title="First"))
    r2 = client.post("/expenses", json=sample_expense(title="Second"))
    r3 = client.post("/expenses", json=sample_expense(title="Third"))
    assert r1.json()["id"] == 1
    assert r2.json()["id"] == 2
    assert r3.json()["id"] == 3


def test_add_multiple_expenses_with_different_data(client):
    """Test adding expenses with varied amounts and categories."""
    expenses = [
        sample_expense(title="Gas", amount=50.0, category="Travel"),
        sample_expense(title="Movie", amount=15.0, category="Entertainment"),
        sample_expense(title="Utilities", amount=120.0, category="Bills"),
    ]
    for exp in expenses:
        response = client.post("/expenses", json=exp)
        assert response.status_code == 201

    # Verify all were added
    all_expenses = client.get("/expenses").json()
    assert len(all_expenses) == 3


# ============================================================================
# VIEW EXPENSES (CRUD - Read)
# ============================================================================


def test_get_all_expenses_empty(client):
    """Test that GET /expenses returns empty list when no expenses exist."""
    response = client.get("/expenses")
    assert response.status_code == 200
    assert response.json() == []


def test_get_all_expenses_returns_all_added(client):
    """Test that GET /expenses returns all previously added expenses."""
    client.post("/expenses", json=sample_expense())
    client.post("/expenses", json=sample_expense(title="Travel"))
    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 2


# ============================================================================
# DELETE EXPENSE (CRUD - Delete)
# ============================================================================


def test_delete_expense_success(client):
    """Test that deleting an existing expense returns 200 and removes it."""
    created = client.post("/expenses", json=sample_expense()).json()
    response = client.delete(f"/expenses/{created['id']}")
    assert response.status_code == 200
    assert "deleted_expense" in response.json()

    # Verify it's gone
    remaining = client.get("/expenses").json()
    assert len(remaining) == 0


def test_delete_expense_not_found(client):
    """Test that deleting non-existent expense returns 404."""
    response = client.delete("/expenses/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_delete_maintains_id_uniqueness(client):
    """Test that deleting expense 1 and adding new doesn't reuse id 1."""
    client.post("/expenses", json=sample_expense(title="Expense 1"))
    client.post("/expenses", json=sample_expense(title="Expense 2"))
    client.delete("/expenses/1")  # Delete first
    r3 = client.post("/expenses", json=sample_expense(title="Expense 3"))
    assert r3.json()["id"] == 3  # Not 1 or 2


# ============================================================================
# CATEGORY FILTERING
# ============================================================================


def test_filter_by_category_case_insensitive(client):
    """Test that category filtering is case-insensitive."""
    client.post("/expenses", json=sample_expense(title="Groceries", category="Food"))
    client.post("/expenses", json=sample_expense(title="Snacks", category="food"))
    client.post("/expenses", json=sample_expense(title="Travel", category="TRAVEL"))

    response_food = client.get("/expenses/category/Food").json()
    response_food_lower = client.get("/expenses/category/food").json()

    assert len(response_food) == 2
    assert len(response_food_lower) == 2
    assert response_food == response_food_lower


def test_filter_by_category_no_matches(client):
    """Test filtering for a category with no expenses returns empty list."""
    client.post("/expenses", json=sample_expense(category="Food"))
    response = client.get("/expenses/category/Entertainment")
    assert response.status_code == 200
    assert response.json() == []


def test_filter_by_category_returns_correct_expenses(client):
    """Test filtering returns only expenses from the requested category."""
    client.post("/expenses", json=sample_expense(amount=100, category="Food"))
    client.post("/expenses", json=sample_expense(amount=200, category="Travel"))
    client.post("/expenses", json=sample_expense(amount=300, category="Food"))

    response = client.get("/expenses/category/Food").json()
    assert len(response) == 2
    assert all(e["category"].lower() == "food" for e in response)


# ============================================================================
# TOTALS CALCULATION
# ============================================================================


def test_total_empty_expenses(client):
    """Test that total is 0 when no expenses exist."""
    response = client.get("/expenses/total")
    assert response.status_code == 200
    assert response.json()["total"] == 0.0


def test_total_multiple_expenses(client):
    """Test calculating total across multiple expenses."""
    client.post("/expenses", json=sample_expense(amount=100.0))
    client.post("/expenses", json=sample_expense(amount=200.0))
    client.post("/expenses", json=sample_expense(amount=300.0))

    response = client.get("/expenses/total")
    assert response.json()["total"] == 600.0


def test_total_by_category_empty(client):
    """Test that category total is 0 when no expenses in category."""
    client.post("/expenses", json=sample_expense(category="Food"))
    response = client.get("/expenses/total/Entertainment")
    assert response.json()["total"] == 0.0


def test_total_by_category_case_insensitive(client):
    """Test that category total filtering is case-insensitive."""
    client.post("/expenses", json=sample_expense(amount=100, category="Food"))
    client.post("/expenses", json=sample_expense(amount=200, category="food"))

    r_upper = client.get("/expenses/total/FOOD")
    r_lower = client.get("/expenses/total/food")
    r_mixed = client.get("/expenses/total/Food")

    assert r_upper.json()["total"] == 300.0
    assert r_lower.json()["total"] == 300.0
    assert r_mixed.json()["total"] == 300.0


def test_total_by_category_correct_calculation(client):
    """Test that category total only sums matching category."""
    client.post("/expenses", json=sample_expense(amount=100, category="Food"))
    client.post("/expenses", json=sample_expense(amount=50, category="Travel"))
    client.post("/expenses", json=sample_expense(amount=200, category="Food"))

    response = client.get("/expenses/total/Food")
    assert response.json()["total"] == 300.0


# ============================================================================
# VALIDATION & ERROR HANDLING
# ============================================================================


def test_validation_empty_title(client):
    """Test that empty title is rejected with 422."""
    response = client.post("/expenses", json=sample_expense(title=""))
    assert response.status_code == 422
    assert "errors" in response.json()


def test_validation_whitespace_only_title(client):
    """Test that whitespace-only title is rejected."""
    response = client.post("/expenses", json=sample_expense(title="   "))
    assert response.status_code == 422


def test_validation_empty_category(client):
    """Test that empty category is rejected with 422."""
    response = client.post("/expenses", json=sample_expense(category=""))
    assert response.status_code == 422


def test_validation_whitespace_only_category(client):
    """Test that whitespace-only category is rejected."""
    response = client.post("/expenses", json=sample_expense(category="   "))
    assert response.status_code == 422


def test_validation_negative_amount(client):
    """Test that negative amount is rejected."""
    response = client.post("/expenses", json=sample_expense(amount=-100))
    assert response.status_code == 422


def test_validation_zero_amount(client):
    """Test that zero amount is rejected (must be > 0)."""
    response = client.post("/expenses", json=sample_expense(amount=0))
    assert response.status_code == 422


def test_validation_large_amount(client):
    """Test that very large amounts are accepted."""
    response = client.post("/expenses", json=sample_expense(amount=999999999.99))
    assert response.status_code == 201


def test_validation_invalid_date_format(client):
    """Test that invalid date format is rejected."""
    response = client.post("/expenses", json=sample_expense(date="15-06-2024"))
    assert response.status_code == 422


def test_validation_invalid_date_nonexistent(client):
    """Test that non-existent dates are rejected (e.g., Feb 30)."""
    response = client.post("/expenses", json=sample_expense(date="2024-02-30"))
    assert response.status_code == 422


def test_validation_missing_required_fields(client):
    """Test that missing required fields return 422."""
    response = client.post("/expenses", json={"title": "Incomplete"})
    assert response.status_code == 422


def test_validation_multiple_errors(client):
    """Test that multiple validation errors are reported."""
    response = client.post(
        "/expenses", json={"title": "", "amount": -100, "category": "", "date": "bad"}
    )
    assert response.status_code == 422
    errors = response.json()["errors"]
    assert len(errors) >= 2  # At least title/amount/category/date errors


# ============================================================================
# FILE HANDLING (Edge Cases)
# ============================================================================


def test_missing_json_file_returns_empty_list(monkeypatch):
    """Test that API treats missing file as empty data."""
    tmp_dir = tempfile.mkdtemp()
    tmp_file = os.path.join(tmp_dir, "nonexistent.json")

    monkeypatch.setattr(config, "DATA_FILE", tmp_file)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_file)

    with TestClient(app) as test_client:
        response = test_client.get("/expenses")
        assert response.status_code == 200
        assert response.json() == []


def test_empty_json_file_returns_empty_list(monkeypatch):
    """Test that completely empty file is treated as empty data."""
    tmp_dir = tempfile.mkdtemp()
    tmp_file = os.path.join(tmp_dir, "empty.json")
    with open(tmp_file, "w") as f:
        f.write("")

    monkeypatch.setattr(config, "DATA_FILE", tmp_file)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_file)

    with TestClient(app) as test_client:
        response = test_client.get("/expenses")
        assert response.status_code == 200
        assert response.json() == []


def test_corrupted_json_file_returns_empty_list(monkeypatch):
    """Test that corrupted JSON is treated gracefully (fail-safe)."""
    tmp_dir = tempfile.mkdtemp()
    tmp_file = os.path.join(tmp_dir, "corrupted.json")
    with open(tmp_file, "w") as f:
        f.write('[{"title": "broken", "amount": 100,')  # Incomplete JSON

    monkeypatch.setattr(config, "DATA_FILE", tmp_file)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_file)

    with TestClient(app) as test_client:
        response = test_client.get("/expenses")
        assert response.status_code == 200
        assert response.json() == []


def test_json_file_with_non_list_returns_empty_list(monkeypatch):
    """Test that JSON that isn't an array is treated as empty."""
    tmp_dir = tempfile.mkdtemp()
    tmp_file = os.path.join(tmp_dir, "not_list.json")
    with open(tmp_file, "w") as f:
        f.write('{"not": "a list"}')

    monkeypatch.setattr(config, "DATA_FILE", tmp_file)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_file)

    with TestClient(app) as test_client:
        response = test_client.get("/expenses")
        assert response.status_code == 200
        assert response.json() == []


# ============================================================================
# ADDITIONAL EDGE CASES
# ============================================================================


def test_duplicate_titles_allowed(client):
    """Test that expenses can have the same title (title is not unique)."""
    r1 = client.post("/expenses", json=sample_expense(title="Same Title"))
    r2 = client.post("/expenses", json=sample_expense(title="Same Title"))
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["id"] != r2.json()["id"]


def test_floating_point_precision_in_totals(client):
    """Test that small floating point values sum correctly."""
    client.post("/expenses", json=sample_expense(amount=0.1))
    client.post("/expenses", json=sample_expense(amount=0.2))
    response = client.get("/expenses/total")
    total = response.json()["total"]
    assert round(total, 2) == 0.3  # Should round to exactly 0.30


def test_health_endpoint(client):
    """Test that health check endpoint works and returns correct format."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["application"] == "Smart Expense Tracker API"
    assert data["version"] == "1.0.0"


def test_swagger_docs_available(client):
    """Test that Swagger UI documentation is available."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_schema_available(client):
    """Test that OpenAPI schema is available."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "paths" in data
