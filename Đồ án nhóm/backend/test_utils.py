"""
Test Utilities and Fixtures
Provides common test utilities, fixtures, and helpers for testing
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from typing import Generator

from backend.app_api import app
from backend.db import Base, get_db
from backend.models import User, Complaint, AnalysisResult
from backend.logging_config import setup_logging

# Setup test logging (quiet mode)
setup_logging(log_level="WARNING", use_json=False)


# Test database (SQLite in-memory)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """Create a test client with database override"""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session) -> User:
    """Create a test user"""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    user = User(
        email="test@example.com",
        hashed_password=pwd_context.hash("testpassword"),
        is_admin=False
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session) -> User:
    """Create a test admin user"""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    admin = User(
        email="admin@example.com",
        hashed_password=pwd_context.hash("adminpassword"),
        is_admin=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture
def test_complaint(db_session, test_user) -> Complaint:
    """Create a test complaint"""
    complaint = Complaint(
        user_id=test_user.id,
        text="Sản phẩm này rất tệ, tôi không hài lòng",
        processed_text="Sản phẩm này rất tệ, tôi không hài lòng"
    )
    db_session.add(complaint)
    db_session.commit()
    db_session.refresh(complaint)
    return complaint


@pytest.fixture
def api_key() -> str:
    """Get test API key"""
    import os
    return os.environ.get("TEST_API_KEY", "test-api-key-123")


@pytest.fixture
def auth_headers(api_key: str) -> dict:
    """Get authentication headers"""
    return {"x-api-key": api_key}


def create_test_analysis_result(
    db_session,
    complaint: Complaint,
    sentiment_label: str = "NEGATIVE",
    sentiment_score: float = 0.85
) -> AnalysisResult:
    """Helper to create test analysis result"""
    result = AnalysisResult(
        complaint_id=complaint.id,
        sentiment_label=sentiment_label,
        sentiment_score=sentiment_score,
        summary="Test summary",
        keywords="tệ, không hài lòng",
        urgency_score=0.7,
        urgency_routing="HIGH"
    )
    db_session.add(result)
    db_session.commit()
    db_session.refresh(result)
    return result

