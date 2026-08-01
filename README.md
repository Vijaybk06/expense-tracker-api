# Smart Expense Tracker API

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009485)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A **lightweight, production-ready REST API** for personal expense tracking built with FastAPI and Python. Data is persisted locally in JSON with no database setup required.

## Table of Contents

- [Features](#features)
- [Project Architecture](#project-architecture)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Running the Server](#running-the-server)
- [Running Tests](#running-tests)
- [API Documentation](#api-documentation)
- [API Endpoints](#api-endpoints)
- [Example Usage](#example-usage)
- [Request & Response Examples](#request--response-examples)
- [Project Structure](#project-structure)
- [Error Handling](#error-handling)
- [Future Improvements](#future-improvements)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features

### Core Functionality
- ✅ **Add expenses** with automatic ID generation
- ✅ **View all expenses** or filter by category (case-insensitive)
- ✅ **Calculate totals** overall or per category
- ✅ **Delete expenses** by ID with confirmation
- ✅ **Health check** endpoint for monitoring

### Production Quality
- 📋 **Comprehensive Swagger/OpenAPI documentation** with examples for every endpoint
- 🧪 **36 unit tests** covering happy paths, validation, and edge cases (100% passing)
- 📝 **Professional docstrings** (Google style) on every function and class
- 🔒 **Strong input validation** (Pydantic) and error handling (400/404/422/500)
- 📊 **Structured logging** (INFO/WARNING/ERROR) for debugging and monitoring
- 💾 **Graceful file handling** (missing, empty, corrupted JSON all fail-safe)
- 🐍 **Full type hints** on all public functions
- 📄 **MIT licensed** and GitHub-ready

---

## Project Architecture

### Layered Design

```
┌──────────────────────────────┐
│          main.py             │  ← FastAPI app + Swagger config
│    exception handlers        │
└────────────────┬─────────────┘
                 │
┌────────────────▼─────────────┐
│         routes.py            │  ← HTTP endpoints + response models
└────────────────┬─────────────┘
        ┌────────┴────────┐
        ▼                  ▼
┌───────────────┐  ┌──────────────┐
│   models.py   │  │   utils.py   │
│  (Validation) │  │  (Business   │
│               │  │   Logic)     │
└───────────────┘  └──────────────┘
        │                  │
        └────────┬─────────┘
                 ▼
        ┌──────────────────┐
        │  storage.py      │  ← File I/O (only module touching disk)
        └─────────┬────────┘
                  ▼
        ┌──────────────────┐
        │  expenses.json   │  ← Local data file
        └──────────────────┘
        
logger.py provides structured logging across all modules.
config.py centralizes configuration and constants.
```

### Design Principles

1. **Single Responsibility**: Each module has one job (routes, validation, storage, utilities).
2. **Resilience**: Storage layer fails gracefully (corrupted files don't crash the API).
3. **Testability**: Pure functions (utils.py) are easy to unit test independently.
4. **Security**: Never expose internal exceptions to clients; log details internally.
5. **Maintainability**: Full type hints, docstrings, and logging for clarity.

---

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.12+ |
| Web Framework | FastAPI | 0.115.0 |
| Server | Uvicorn | 0.30.6 |
| Validation | Pydantic | 2.9.2 |
| Testing | pytest | 8.3.3 |
| HTTP Client (testing) | httpx | 0.27.2 |
| Storage | JSON file | (no database) |

---

## Installation

### Prerequisites

- Python 3.12 or higher
- pip (Python package manager)
- ~100 MB free disk space

### Step 1: Clone/Extract the Project

```bash
# If you have a git repo:
git clone <your-repo-url>
cd expense-tracker-api

# Or extract from zip:
unzip expense-tracker-api.zip
cd expense-tracker-api
```

### Step 2: Create a Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (ASGI server)
- Pydantic (request/response validation)
- pytest (testing framework)
- httpx (HTTP client for testing)

---

## Running the Server

### Start the Development Server

```bash
uvicorn src.main:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started server process [12345]
```

### Access the API

- **API Base URL:** http://127.0.0.1:8000
- **Swagger UI (Interactive Docs):** http://127.0.0.1:8000/docs
- **ReDoc (Alternative Docs):** http://127.0.0.1:8000/redoc
- **Health Check:** http://127.0.0.1:8000/

### Production Deployment

For production, use:
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### Expected Output

```
tests/test_api.py::test_add_expense_success PASSED                       [  2%]
tests/test_api.py::test_add_expense_generates_incrementing_ids PASSED    [  5%]
...
============================== 36 passed in 1.20s ============================
```

### Run Specific Test

```bash
pytest tests/test_api.py::test_add_expense_success -v
```

### Test Coverage Report

```bash
pytest tests/ --cov=src --cov-report=html
# Opens htmlcov/index.html in browser
```

---

## API Documentation

### Swagger UI

The interactive API documentation is available at **http://127.0.0.1:8000/docs**

In Swagger UI, you can:
- View all endpoints with descriptions and examples
- See request/response schemas
- Click "Try it out" to test endpoints directly
- View status codes and error responses

### OpenAPI Schema

The raw OpenAPI schema is available at http://127.0.0.1:8000/openapi.json

---

## API Endpoints

| Method | Endpoint | Status | Description |
|--------|----------|--------|-------------|
| GET | `/` | 200 | Health check - returns status, app name, version |
| POST | `/expenses` | 201 | Create new expense (auto-generates ID) |
| GET | `/expenses` | 200 | Get all expenses |
| GET | `/expenses/category/{category}` | 200 | Filter expenses by category (case-insensitive) |
| GET | `/expenses/total` | 200 | Calculate total of all expenses |
| GET | `/expenses/total/{category}` | 200 | Calculate total for a specific category |
| DELETE | `/expenses/{id}` | 200 | Delete an expense by ID |

### Error Status Codes

| Code | Scenario |
|------|----------|
| **400** | Bad request (malformed input) |
| **404** | Expense not found |
| **422** | Validation error (invalid title, amount, date, etc.) |
| **500** | Internal server error (unexpected exception) |

---

## Example Usage

### 1. Health Check

```bash
curl http://127.0.0.1:8000/
```

**Response (200):**
```json
{
  "status": "healthy",
  "application": "Smart Expense Tracker API",
  "version": "1.0.0"
}
```

### 2. Create an Expense

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Grocery shopping",
    "amount": 45.99,
    "category": "Food",
    "date": "2024-06-15"
  }'
```

**Response (201):**
```json
{
  "id": 1,
  "title": "Grocery shopping",
  "amount": 45.99,
  "category": "Food",
  "date": "2024-06-15"
}
```

### 3. Get All Expenses

```bash
curl http://127.0.0.1:8000/expenses
```

**Response (200):**
```json
[
  {
    "id": 1,
    "title": "Grocery shopping",
    "amount": 45.99,
    "category": "Food",
    "date": "2024-06-15"
  },
  {
    "id": 2,
    "title": "Gas",
    "amount": 50.00,
    "category": "Travel",
    "date": "2024-06-15"
  }
]
```

### 4. Filter by Category

```bash
curl http://127.0.0.1:8000/expenses/category/Food
```

**Response (200):** Same structure as above, only matching category.

### 5. Get Total

```bash
curl http://127.0.0.1:8000/expenses/total
```

**Response (200):**
```json
{
  "total": 95.99
}
```

### 6. Get Total by Category

```bash
curl http://127.0.0.1:8000/expenses/total/Food
```

**Response (200):**
```json
{
  "category": "Food",
  "total": 45.99
}
```

### 7. Delete an Expense

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/1
```

**Response (200):**
```json
{
  "message": "Expense deleted successfully",
  "deleted_expense": {
    "id": 1,
    "title": "Grocery shopping",
    "amount": 45.99,
    "category": "Food",
    "date": "2024-06-15"
  }
}
```

### 8. Error Response (Not Found)

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/999
```

**Response (404):**
```json
{
  "detail": "Expense with id 999 not found"
}
```

### 9. Error Response (Validation)

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "amount": -100, "category": "Food", "date": "2024-06-15"}'
```

**Response (422):**
```json
{
  "detail": "Validation failed",
  "errors": [
    {
      "field": "amount",
      "message": "Value error, amount must be greater than 0"
    }
  ]
}
```

---

## Request & Response Examples

### Valid Expense Request

```json
{
  "title": "Grocery shopping at Whole Foods",
  "amount": 45.99,
  "category": "Food",
  "date": "2024-06-15"
}
```

**Validation Rules:**
- `title`: 1-255 characters, non-empty, cannot be whitespace-only
- `amount`: Must be > 0, accepts decimals (e.g., 45.99)
- `category`: 1-50 characters, non-empty, cannot be whitespace-only
- `date`: Must be in `YYYY-MM-DD` format and represent a real calendar date

### Valid Expense Response

```json
{
  "id": 1,
  "title": "Grocery shopping at Whole Foods",
  "amount": 45.99,
  "category": "Food",
  "date": "2024-06-15"
}
```

---

## Project Structure

```
expense-tracker-api/
│
├── README.md                 # This file
├── LICENSE                   # MIT License
├── AI_NOTES.md              # AI usage documentation
├── requirements.txt         # Python dependencies (pinned versions)
├── .gitignore              # Git ignore rules
├── expenses.json           # Local JSON "database" (auto-created)
│
├── src/
│   ├── __init__.py         # Package marker
│   ├── main.py             # FastAPI app + exception handlers
│   ├── routes.py           # All HTTP endpoints
│   ├── models.py           # Pydantic validation models
│   ├── storage.py          # JSON file I/O
│   ├── utils.py            # Pure helper functions
│   ├── config.py           # Configuration & constants
│   └── logger.py           # Centralized logging setup
│
└── tests/
    ├── __init__.py         # Package marker
    └── test_api.py         # 36 unit tests (all passing)
```

---

## Error Handling

### HTTP Status Codes

The API returns standard HTTP status codes with consistent JSON error responses:

```json
{
  "detail": "Human-readable error message",
  "errors": [...]  // Optional, present for 422 validation errors
}
```

### 400 Bad Request
Returned when the request is malformed (e.g., invalid JSON).

### 404 Not Found
Returned when trying to delete an expense that doesn't exist.

```json
{
  "detail": "Expense with id 999 not found"
}
```

### 422 Validation Error
Returned when Pydantic validation fails on request fields.

```json
{
  "detail": "Validation failed",
  "errors": [
    {"field": "title", "message": "title cannot be empty or contain only whitespace"},
    {"field": "amount", "message": "Value error, amount must be greater than 0"}
  ]
}
```

### 500 Internal Server Error
Returned when an unexpected error occurs (e.g., file I/O failure). The actual error is logged internally (never returned to client) for security.

```json
{
  "detail": "An unexpected error occurred. Please try again later."
}
```

---

## Future Improvements

### Short Term
- [ ] Add pagination to `GET /expenses` (e.g., `?limit=10&offset=0`)
- [ ] Add date range filtering (e.g., `?from=2024-01-01&to=2024-12-31`)
- [ ] Add sorting options (e.g., `?sort=date&order=desc`)
- [ ] Add `PUT /expenses/{id}` to update existing expenses
- [ ] Add CSV export of expenses

### Medium Term
- [ ] Swap JSON storage for SQLite (for concurrency)
- [ ] Add user authentication (JWT tokens)
- [ ] Add multiple users/accounts
- [ ] Persistent logging to a log file
- [ ] Add static type checking (mypy) to CI

### Long Term
- [ ] Web UI (React/Vue frontend)
- [ ] Mobile app (React Native/Flutter)
- [ ] Cloud deployment (AWS Lambda, GCP Cloud Run)
- [ ] PostgreSQL backend for scalability
- [ ] Multi-user support with permissions

---

## Troubleshooting

### "Port 8000 already in use"

If port 8000 is already in use, run on a different port:

```bash
uvicorn src.main:app --port 8001
```

Then access the API at http://127.0.0.1:8001

### "ModuleNotFoundError: No module named 'fastapi'"

Make sure you've activated the virtual environment and installed dependencies:

```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### "expenses.json is not readable"

If you get permission errors with the JSON file, check file permissions:

```bash
# On macOS/Linux:
ls -la expenses.json
# Should be readable/writable by your user

# Delete and let the API recreate it:
rm expenses.json
# The file will be auto-created on first POST to /expenses
```

### Tests fail with "Connection refused"

Make sure the server is not running when you run tests (tests create their own in-memory app):

```bash
# Kill any running uvicorn processes
pkill -f "uvicorn src.main:app"

# Then run tests
pytest tests/ -v
```

### "Python version too old"

This project requires Python 3.12+. Check your version:

```bash
python --version
```

If you have multiple Python versions, use:

```bash
python3.12 -m venv venv
```

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

MIT License allows free use, modification, and distribution with minimal restrictions.

---

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -am 'Add feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

Please ensure all tests pass (`pytest tests/ -v`) before submitting.

---

## Support

For issues, questions, or suggestions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review the [API Documentation](#api-documentation) (Swagger UI)
3. Check test cases in `tests/test_api.py` for usage examples
4. Open an issue on GitHub

---

**Happy expense tracking!** 💰
