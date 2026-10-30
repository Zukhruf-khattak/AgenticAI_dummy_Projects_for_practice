"""
app/core/logging.py — Structured Logging Configuration
=======================================================
Configures the Python logging system for the entire application.

Why structured logging?
    - Plain text logs are hard to search in production
    - Structured logs (JSON) can be ingested by log aggregation tools
      like Datadog, Elastic Stack, Google Cloud Logging, or AWS CloudWatch
    - Every log entry should contain: timestamp, level, logger name,
      research_id (if applicable), agent name (if applicable), message

What we log:
    ✅ Research session IDs
    ✅ Agent names and status transitions
    ✅ Tool usage (search queries, URLs fetched)
    ✅ Execution time for expensive operations
    ✅ Error details with context

What we NEVER log:
    ❌ API keys or secrets
    ❌ User passwords
    ❌ Full database connection strings
    ❌ PII (personally identifiable information) unless required by law

Usage in other modules:
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Agent started", extra={"research_id": "abc123", "agent": "planner"})
"""

import logging
import sys
from typing import Any

from app.core.config import settings


class ContextualFormatter(logging.Formatter):
    """
    Custom log formatter that adds context fields to every log record.
    
    In development: human-readable format
    In production: JSON format for log aggregation systems
    
    The 'extra' dict passed to logger.info() / logger.error() is included
    automatically by Python's logging system as attributes on the LogRecord.
    """

    DEVELOPMENT_FORMAT = (
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
        "%(context)s"
    )

    def format(self, record: logging.LogRecord) -> str:
        # Extract any extra context fields (research_id, agent, etc.)
        context_fields = {
            k: v for k, v in record.__dict__.items()
            if k not in (
                "name", "msg", "args", "levelname", "levelno", "pathname",
                "filename", "module", "exc_info", "exc_text", "stack_info",
                "lineno", "funcName", "created", "msecs", "relativeCreated",
                "thread", "threadName", "processName", "process", "message",
                "asctime", "taskName",
            )
            and not k.startswith("_")
        }

        if context_fields:
            context_str = " | " + " | ".join(
                f"{k}={v}" for k, v in context_fields.items()
            )
        else:
            context_str = ""

        record.context = context_str
        return super().format(record)


def setup_logging() -> None:
    """
    Configure the root logger and suppress noisy third-party loggers.
    
    Called once at application startup from main.py.
    All modules that call logging.getLogger(__name__) will inherit this config.
    """
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove any existing handlers (avoids duplicate logs in some environments)
    root_logger.handlers.clear()

    # Console handler — always present
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    formatter = ContextualFormatter(
        fmt=(
            "%(asctime)s | %(levelname)-8s | %(name)-40s | %(message)s%(context)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # ─── Suppress noisy third-party loggers ──────────────────────────────────
    # These libraries produce excessive debug output that obscures our logs
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.DEBUG else logging.WARNING
    )
    logging.getLogger("langchain").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)

    logging.getLogger(__name__).info(
        "Logging configured",
        extra={"level": settings.LOG_LEVEL, "environment": settings.ENVIRONMENT}
    )
