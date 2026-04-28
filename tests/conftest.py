"""
Pytest fixtures and mocked dependencies.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """Returns a FastAPI TestClient."""
    return TestClient(app)

@pytest.fixture
def mock_code_snippet():
    return "def add(a, b):\n    return a + b"

@pytest.fixture
def mock_test_cases():
    return [
        "assert add(1, 2) == 3",
        "assert add(-1, 1) == 0"
    ]
