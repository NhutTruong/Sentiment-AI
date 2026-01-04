"""
Health Check Tests
Tests for health check endpoints
"""

import pytest
from backend.test_utils import client, db_session


def test_health_check(client):
    """Test basic health check endpoint"""
    response = client.get("/health/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data
    assert "uptime_seconds" in data


def test_liveness_probe(client):
    """Test liveness probe endpoint"""
    response = client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"


def test_readiness_probe(client, db_session):
    """Test readiness probe endpoint"""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert "checks" in data
    assert "database" in data["checks"]


def test_detailed_health_check(client, db_session):
    """Test detailed health check endpoint"""
    response = client.get("/health/detailed")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert "service" in data
    assert "checks" in data
    assert "system" in data

