"""Pytest configuration and fixtures for backend tests."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Provide a test client for FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_hello_response():
    """Sample response data for hello endpoint tests."""
    return {"message": "Hello, World!"}
