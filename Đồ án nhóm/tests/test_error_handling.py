"""
Error Handling Tests
Tests for error handling and exception responses
"""

import pytest
from backend.test_utils import client
from backend.exceptions import (
    ValidationError,
    NotFoundError,
    AuthenticationError,
    RateLimitError
)


def test_validation_error(client):
    """Test validation error handling"""
    # Send invalid request (missing required field)
    response = client.post("/sentiment", json={})
    assert response.status_code == 422
    data = response.json()
    assert "error" in data or "detail" in data


def test_not_found_error(client):
    """Test 404 error handling"""
    response = client.get("/nonexistent-endpoint")
    assert response.status_code == 404


def test_correlation_id_header(client):
    """Test that correlation ID is added to responses"""
    response = client.get("/health/")
    assert "X-Correlation-ID" in response.headers
    correlation_id = response.headers["X-Correlation-ID"]
    assert correlation_id is not None
    assert len(correlation_id) > 0


def test_error_response_format(client):
    """Test that error responses have consistent format"""
    response = client.post("/sentiment", json={})
    assert response.status_code >= 400
    data = response.json()
    # Should have correlation_id in error response
    if isinstance(data, dict):
        # Check if correlation_id is present (may be in detail or top level)
        assert "correlation_id" in data or "X-Correlation-ID" in response.headers

