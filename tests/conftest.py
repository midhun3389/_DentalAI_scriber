"""
Pytest configuration and fixture setups.

Defines global fixtures such as the FastAPI TestClient to be utilized
by individual automated test suites.
"""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(scope="module")
def test_client() -> TestClient:
    """
    Initializes a test client for the FastAPI application.

    Returns:
        TestClient: An instance of TestClient bound to the app.
    """
    return TestClient(app)
