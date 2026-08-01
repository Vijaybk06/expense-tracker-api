"""
main.py

FastAPI application entrypoint and configuration.

Responsibilities:
  - Create and configure the FastAPI app
  - Register route handlers
  - Configure OpenAPI/Swagger documentation
  - Define global exception handlers for consistent error responses
  - Handle validation errors (422) and unexpected errors (500)

Run with: uvicorn src.main:app --reload
"""

from typing import Any, Dict, List

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.config import (
    API_DESCRIPTION,
    API_TAGS_METADATA,
    API_TITLE,
    API_VERSION,
    MSG_INTERNAL_ERROR,
)
from src.logger import get_logger
from src.routes import router

logger = get_logger(__name__)

app = FastAPI(
    title=API_TITLE,
    description=(
        f"{API_DESCRIPTION}\n\n"
        "## Quick Start\n\n"
        "1. **Add an expense**: `POST /expenses` with title, amount, category, date\n"
        "2. **List all**: `GET /expenses`\n"
        "3. **Filter by category**: `GET /expenses/category/Food`\n"
        "4. **Calculate total**: `GET /expenses/total`\n"
        "5. **Delete**: `DELETE /expenses/{id}`\n\n"
        "All dates must be in `YYYY-MM-DD` format. "
        "Data is persisted to a local JSON file - no database setup required."
    ),
    version=API_VERSION,
    openapi_tags=API_TAGS_METADATA,
)

app.include_router(router)


@app.get(
    "/",
    tags=["Health"],
    summary="Health check",
    description="Service status and readiness endpoint. Use for monitoring and uptime checks.",
    response_description="Service health status, name, and version.",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "application": "Smart Expense Tracker API",
                        "version": "1.0.0",
                    }
                }
            },
        }
    },
)
def health_check() -> Dict[str, str]:
    """
    Health check endpoint for monitoring and readiness probes.

    Returns:
        Dictionary with status, application name, and version.
    """
    return {
        "status": "healthy",
        "application": API_TITLE,
        "version": API_VERSION,
    }


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Handle Pydantic validation errors with a structured, readable 422 response.

    Converts FastAPI's default validation error format into a simpler structure
    with field-level error details, making it easier for clients to understand
    what went wrong and how to fix it.

    Args:
        request: The incoming HTTP request.
        exc: The validation error from FastAPI/Pydantic.

    Returns:
        JSON response with status 422 and field-level error details.
    """
    errors: List[Dict[str, str]] = [
        {
            "field": ".".join(str(loc) for loc in err["loc"] if loc != "body"),
            "message": err["msg"],
        }
        for err in exc.errors()
    ]
    logger.warning(
        "Validation error on %s %s: %s", request.method, request.url.path, errors
    )
    return JSONResponse(
        status_code=422,
        content={"detail": "Validation failed", "errors": errors},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catch-all handler for unexpected (non-HTTPException) errors.

    Logs the full exception details (for debugging) but returns only a generic
    error message to the client (for security - never expose internal details
    or stack traces to end users).

    Args:
        request: The incoming HTTP request.
        exc: The unexpected exception.

    Returns:
        JSON response with status 500 and a generic error message.
    """
    logger.error(
        "Unhandled exception on %s %s: %s",
        request.method,
        request.url.path,
        exc,
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": MSG_INTERNAL_ERROR},
    )
