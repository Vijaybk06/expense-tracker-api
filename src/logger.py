"""
logger.py

Centralized logging configuration for the application.

Provides a single `get_logger()` factory that creates consistently formatted
loggers across all modules. All application logs go through this module,
ensuring uniform formatting and level management.

Log levels used:
  - DEBUG: Detailed information for debugging (not typically used in production)
  - INFO: General informational events (app startup, expense CRUD operations)
  - WARNING: Warning-level events (expense not found, file missing)
  - ERROR: Error-level events (JSON decode failure, unexpected exceptions)
  - CRITICAL: Critical system failures (rarely used here)

Log events:
  - Expense created, updated, deleted
  - Expense not found / lookup failures
  - JSON file loaded successfully
  - JSON file saved successfully
  - JSON file missing
  - JSON decode error (corrupted file)
  - Validation errors
  - Unexpected exceptions (with stack trace)
"""

import logging
import sys


def get_logger(name: str) -> logging.Logger:
    """
    Create or retrieve a configured logger for the calling module.

    Loggers are cached by name, so multiple calls for the same name return
    the same logger instance. Handlers are only attached once per logger.

    Args:
        name: Logger name, typically the calling module's __name__.
            Examples: "src.routes", "src.storage", "src.main"

    Returns:
        A logging.Logger instance configured with:
          - INFO level (logs INFO, WARNING, ERROR, CRITICAL)
          - Console (stdout) handler
          - Formatted output with timestamp, level, logger name, message
          - No propagation to root logger (prevents duplicate logs)

    Example:
        >>> logger = get_logger(__name__)  # In src/routes.py
        >>> logger.info("Expense added: id=%d", expense_id)
        # Output: 2024-08-01 10:30:45 | INFO | src.routes | Expense added: id=1
    """
    logger = logging.getLogger(name)

    # Only configure handlers once per logger instance
    if not logger.handlers:
        logger.setLevel(logging.INFO)

        # Console (stdout) handler with structured formatting
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        # Prevent logs from propagating to root logger (avoids duplicate logs)
        logger.propagate = False

    return logger
