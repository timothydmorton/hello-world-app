"""Structured logging configuration using structlog."""

import logging
import logging.config
import sys
from typing import Any

import structlog

from app.settings import Settings


def configure_logging(settings: Settings) -> None:
    """Configure structured logging for the application.

    Sets up structlog with appropriate renderers for development and production,
    bridges Uvicorn/stdlib logging to structlog, and configures processors.

    Args:
        settings: Application settings containing logging configuration
    """
    # Configure structlog processors
    processors = [
        structlog.contextvars.merge_contextvars,
        _add_correlation_id,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="ISO", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        _add_service_metadata,
    ]

    # Configure renderer based on settings
    if settings.effective_log_format == "pretty":
        renderer = structlog.dev.ConsoleRenderer(colors=True)
    else:  # json format
        renderer = structlog.processors.JSONRenderer()

    # Configure structlog
    structlog.configure(
        processors=[*processors, renderer],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure stdlib logging to bridge to structlog
    _configure_stdlib_logging(settings)


def _add_correlation_id(
    _logger: Any, _method_name: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """Add correlation ID to all log events."""
    import structlog.contextvars

    # Get correlation ID from context variables
    correlation_id = structlog.contextvars.get_contextvars().get("correlation_id")
    if correlation_id:
        event_dict["request_id"] = correlation_id

    return event_dict


def _add_service_metadata(
    _logger: Any, _method_name: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """Add service metadata to all log events."""
    from app import __version__

    event_dict["service"] = "hello-world-api"
    event_dict["version"] = __version__
    event_dict["env"] = "development"  # TODO: Add environment detection

    return event_dict


def _configure_stdlib_logging(settings: Settings) -> None:
    """Configure stdlib logging to bridge to structlog."""

    # Use structlog's built-in stdlib integration
    structlog.configure(
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure basic logging to use structlog
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )

    # Set up stdlib loggers to use structlog
    for logger_name in ["uvicorn", "uvicorn.access", "uvicorn.error", "fastapi", "app"]:
        logger = logging.getLogger(logger_name)
        logger.handlers = []
        logger.addHandler(logging.StreamHandler(sys.stdout))
        logger.setLevel(getattr(logging, settings.log_level.upper()))
        logger.propagate = False


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Get a structured logger instance.

    Args:
        name: Logger name. If None, uses the calling module's name.

    Returns:
        Configured structlog logger instance
    """
    return structlog.get_logger(name)
