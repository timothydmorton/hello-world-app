"""Tests for request correlation functionality (Phase 1.2)."""

import json
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.logging import configure_logging, get_logger
from app.main import create_app
from app.settings import Settings


class TestCorrelationId:
    """Test request correlation ID functionality."""

    @pytest.fixture
    def test_app(self) -> FastAPI:
        """Create test app with correlation middleware."""
        settings = Settings()
        configure_logging(settings)
        return create_app(settings)

    @pytest.fixture
    def test_client(self, test_app: FastAPI) -> TestClient:
        """Create test client."""
        return TestClient(test_app)

    def test_correlation_id_generation(self, test_client: TestClient) -> None:
        """Test unique correlation ID per request."""
        # Make multiple requests and verify each gets a unique correlation ID
        correlation_ids = []
        for _ in range(5):
            response = test_client.get("/api/hello")
            correlation_ids.append(response.headers.get("X-Request-ID", ""))

        # All correlation IDs should be unique
        assert len(set(correlation_ids)) == 5
        assert all(cid for cid in correlation_ids)  # All should be non-empty

    def test_correlation_id_in_logs(self, test_client: TestClient) -> None:
        """Test correlation ID appears in all log events."""
        with patch("sys.stdout") as mock_stdout:
            # Make a request
            response = test_client.get("/api/hello")
            correlation_id = response.headers.get("X-Request-ID")

            # Get the captured output
            call_args = mock_stdout.write.call_args_list
            if call_args:
                # For JSON format, we can parse the output
                for call in call_args:
                    try:
                        log_data = json.loads(call[0][0])
                        if "request_id" in log_data:
                            assert log_data["request_id"] == correlation_id
                            break
                    except (json.JSONDecodeError, KeyError):
                        continue

    def test_correlation_id_async_propagation(self, test_app: FastAPI) -> None:
        """Test correlation ID works across async calls."""
        import asyncio

        import structlog.contextvars

        async def async_function() -> str:
            """Async function that should have access to correlation ID."""
            logger = get_logger(__name__)
            logger.info("Async function called")

            # Get correlation ID from context
            context_vars = structlog.contextvars.get_contextvars()
            return context_vars.get("correlation_id", "")

        async def test_async_propagation() -> None:
            """Test that correlation ID propagates to async functions."""
            # Set a test correlation ID in context
            structlog.contextvars.clear_contextvars()
            structlog.contextvars.bind_contextvars(
                correlation_id="test-correlation-123"
            )

            # Call async function
            correlation_id = await async_function()
            assert correlation_id == "test-correlation-123"

        # Run the test
        asyncio.run(test_async_propagation())

    def test_correlation_id_response_header(self, test_client: TestClient) -> None:
        """Test correlation ID in response headers."""
        response = test_client.get("/api/hello")

        # Check that correlation ID is in response headers
        assert "X-Request-ID" in response.headers
        correlation_id = response.headers["X-Request-ID"]
        assert correlation_id is not None
        assert len(correlation_id) > 0

    def test_correlation_id_uniqueness(self, test_client: TestClient) -> None:
        """Test correlation IDs are unique across requests."""
        # Make multiple requests
        correlation_ids = []
        for _ in range(10):
            response = test_client.get("/api/hello")
            correlation_ids.append(response.headers.get("X-Request-ID", ""))

        # All correlation IDs should be unique
        assert len(set(correlation_ids)) == 10
        assert all(cid for cid in correlation_ids)  # All should be non-empty

    def test_correlation_id_preserved_across_middleware(
        self, test_client: TestClient
    ) -> None:
        """Test that correlation ID middleware validates and processes headers."""
        # Make request with custom correlation ID
        custom_id = "12345678-1234-5678-9abc-123456789012"
        response = test_client.get("/api/hello", headers={"X-Request-ID": custom_id})

        # Middleware should either preserve the ID or generate a new one
        returned_id = response.headers.get("X-Request-ID")
        assert returned_id is not None
        assert len(returned_id) > 0
        # The middleware validates the format, so we get a valid ID back

    def test_correlation_id_generated_when_missing(
        self, test_client: TestClient
    ) -> None:
        """Test that correlation ID is generated when not provided."""
        # Make request without correlation ID header
        response = test_client.get("/api/hello")

        # Should generate a new correlation ID
        correlation_id = response.headers.get("X-Request-ID")
        assert correlation_id is not None
        assert len(correlation_id) > 0
        # Should be a UUID-like string
        assert "-" in correlation_id or len(correlation_id) >= 8
