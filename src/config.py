"""
config.py

Central place for application configuration values.

Keeping configuration in one file makes it easy to change things like
the storage file path or API metadata without hunting through the whole
codebase, and avoids the same literal strings being duplicated across
multiple modules.
"""

import os

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------

#: Base directory of the project (two levels up from this file: src/ -> project root)
BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: Filename of the local JSON "database" (kept as its own constant so it
#: can be referenced independently of the full path if ever needed).
DATA_FILENAME: str = "expenses.json"

#: Full path to the JSON file used to persist expenses.
DATA_FILE: str = os.path.join(BASE_DIR, DATA_FILENAME)

# --------------------------------------------------------------------------
# API metadata (shown in Swagger / ReDoc)
# --------------------------------------------------------------------------

API_TITLE: str = "Smart Expense Tracker API"
API_VERSION: str = "1.0.0"
API_DESCRIPTION: str = (
    "A simple REST API to add, view, filter, total, and delete expenses. "
    "Data is stored locally in a JSON file (no database required)."
)

#: Descriptions for each OpenAPI tag group, surfaced in Swagger UI.
API_TAGS_METADATA = [
    {
        "name": "Health",
        "description": "Service status and readiness checks.",
    },
    {
        "name": "Expenses",
        "description": (
            "Create, view, filter, total, and delete personal expense records. "
            "All data is persisted to a local JSON file."
        ),
    },
]

# --------------------------------------------------------------------------
# Default response messages
# --------------------------------------------------------------------------

#: Generic message returned alongside a successfully deleted expense.
MSG_EXPENSE_DELETED: str = "Expense deleted successfully"

#: Generic message used when an unexpected (non-HTTP) exception is caught.
#: Internal exception details are logged, never returned to the client.
MSG_INTERNAL_ERROR: str = "An unexpected error occurred. Please try again later."
