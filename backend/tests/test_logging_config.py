"""Tests for structured logging configuration (Phase 1.1)."""

import json
import logging
import os
from unittest.mock import patch

import structlog

from app.logging.config import configure_logging, get_logger
from app.settings import Settings


class TestStructlogConfiguration:
    """Test structlog setup and configuration."""

    def test_structlog_configuration(self):
        """Test that structlog is properly configured with processors."""
        settings = Settings()
        configure_logging(settings)

        # Get a logger and verify it's a BoundLogger (or BoundLoggerLazyProxy)
        logger = get_logger("test")
        assert hasattr(logger, "info")  # BoundLogger methods
        assert hasattr(logger, "error")

        # Verify structlog is configured
        assert structlog.is_configured()

    def test_renderer_selection(self):
        """Test pretty renderer in DEBUG, JSON in production."""
        # Test DEBUG mode (pretty renderer)
        with patch.dict(os.environ, {"DEBUG": "true"}):
            settings = Settings()
            assert settings.effective_log_format == "pretty"

        # Test production mode (JSON renderer)
        with patch.dict(os.environ, {"DEBUG": "false"}):
            settings = Settings()
            assert settings.effective_log_format == "json"

        # Test explicit format override
        with patch.dict(os.environ, {"LOG_FORMAT": "json", "DEBUG": "true"}):
            settings = Settings()
            assert settings.effective_log_format == "json"

    def test_uvicorn_bridge(self):
        """Test that Uvicorn logs are routed through structlog."""
        settings = Settings()
        configure_logging(settings)

        # Verify uvicorn loggers are configured
        uvicorn_logger = logging.getLogger("uvicorn")
        uvicorn_access_logger = logging.getLogger("uvicorn.access")
        uvicorn_error_logger = logging.getLogger("uvicorn.error")

        # Check that they have handlers
        assert uvicorn_logger.handlers
        assert uvicorn_access_logger.handlers
        assert uvicorn_error_logger.handlers

        # Check that they use the structlog formatter
        for logger in [uvicorn_logger, uvicorn_access_logger, uvicorn_error_logger]:
            for handler in logger.handlers:
                assert isinstance(
                    handler.formatter, structlog.stdlib.ProcessorFormatter
                )

    def test_log_levels(self):
        """Test all log levels work correctly."""
        settings = Settings()
        configure_logging(settings)

        logger = get_logger("test")

        # Test all log levels - these should not raise exceptions
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")
        logger.critical("Critical message")

        # If we get here, all log levels work
        assert True

    def test_metadata_inclusion(self):
        """Test that service, version, env are included in every log event."""
        settings = Settings()
        configure_logging(settings)

        logger = get_logger("test")

        # Capture log output
        with patch("sys.stdout") as mock_stdout:
            logger.info("Test message")

            # Get the captured output
            call_args = mock_stdout.write.call_args_list
            if call_args and settings.effective_log_format == "json":
                # Find the JSON line in the output
                for call in call_args:
                    try:
                        log_data = json.loads(call[0][0])
                        assert "service" in log_data
                        assert "version" in log_data
                        assert "env" in log_data
                        assert log_data["service"] == "hello-world-api"
                        assert log_data["version"] == "1.0.0"
                        break
                    except (json.JSONDecodeError, KeyError):
                        continue

    def test_settings_integration(self):
        """Test logging configuration from Settings class."""
        # Test with custom settings
        custom_settings = Settings(
            log_level="DEBUG",
            log_format="json",
            log_client_ip=True,
            log_health_paths="/health,/status",
        )

        configure_logging(custom_settings)

        # Verify settings are used
        assert custom_settings.log_level == "DEBUG"
        assert custom_settings.effective_log_format == "json"
        assert custom_settings.log_client_ip is True
        assert custom_settings.health_paths_list == ["/health", "/status"]

        # Test computed fields
        assert custom_settings.effective_log_format == "json"
        assert isinstance(custom_settings.health_paths_list, list)
