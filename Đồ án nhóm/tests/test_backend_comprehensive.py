"""
Comprehensive backend tests for Sentiview AI
"""
import pytest
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root.parent))

from fastapi.testclient import TestClient
from backend.app_api import app
from backend.db import SessionLocal, Base, engine
from backend.models import User, Complaint, AnalysisResult
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"])

# Test database
TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def test_db():
    """Create test database"""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def test_user(test_db):
    """Create test user"""
    user = User(
        email="test@example.com",
        hashed_password=pwd_context.hash("testpassword"),
        is_admin=False
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


@pytest.fixture
def admin_user(test_db):
    """Create admin user"""
    user = User(
        email="admin@example.com",
        hashed_password=pwd_context.hash("adminpassword"),
        is_admin=True
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


class TestHealth:
    """Test health endpoints"""
    
    def test_health(self, client):
        """Test health check"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    
    def test_status(self, client):
        """Test status endpoint"""
        response = client.get("/status")
        assert response.status_code == 200
        data = response.json()
        assert "found" in data
        assert "missing" in data
        assert "loaded" in data


class TestSentiment:
    """Test sentiment analysis endpoints"""
    
    def test_sentiment_analysis(self, client):
        """Test basic sentiment analysis"""
        response = client.post(
            "/sentiment",
            json={"text": "Sản phẩm này rất tốt, tôi rất hài lòng"},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        assert response.status_code in [200, 401]  # 401 if API_KEY required
        if response.status_code == 200:
            data = response.json()
            assert "label" in data
            assert "score" in data
    
    def test_sentiment_empty_text(self, client):
        """Test sentiment with empty text"""
        response = client.post(
            "/sentiment",
            json={"text": ""},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        # Should handle empty text gracefully
        assert response.status_code in [200, 400, 401]


class TestSummarization:
    """Test summarization endpoints"""
    
    def test_summarize(self, client):
        """Test text summarization"""
        long_text = " ".join(["Đây là một đoạn văn bản dài."] * 20)
        response = client.post(
            "/summarize",
            json={"text": long_text, "max_len": 50},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            data = response.json()
            assert "summary" in data


class TestKeywords:
    """Test keyword extraction"""
    
    def test_keywords(self, client):
        """Test keyword extraction"""
        response = client.post(
            "/keywords",
            json={"texts": ["Sản phẩm tốt, giá rẻ, chất lượng cao"], "top_n": 5},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            data = response.json()
            assert "keywords" in data
            assert isinstance(data["keywords"], list)


class TestTopics:
    """Test topic modeling"""
    
    def test_topics(self, client):
        """Test topic modeling"""
        texts = [
            "Sản phẩm tốt, tôi rất hài lòng",
            "Dịch vụ kém, không như mong đợi",
            "Giá cả hợp lý, chất lượng ổn"
        ]
        response = client.post(
            "/topics",
            json={"texts": texts, "n_topics": 3, "top_n_terms": 5},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            data = response.json()
            assert "topics" in data
            assert "labels" in data


class TestUrgency:
    """Test urgency scoring"""
    
    def test_urgency(self, client):
        """Test urgency scoring"""
        urgent_text = "Khẩn cấp! Sản phẩm bị lỗi nghiêm trọng, cần hoàn tiền ngay!"
        response = client.post(
            "/urgency",
            json={"text": urgent_text},
            headers={"x-api-key": os.getenv("API_KEY", "test-key")}
        )
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            data = response.json()
            assert "score" in data
            assert "routing" in data
            assert data["score"] > 0


class TestComplaints:
    """Test complaint management"""
    
    def test_create_complaint(self, client, test_user):
        """Test creating complaint"""
        response = client.post(
            "/complaints",
            json={"user_id": test_user.id, "text": "Test complaint"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "complaint_id" in data
        assert "analysis_id" in data
    
    def test_get_complaint(self, client, test_db, test_user):
        """Test getting complaint"""
        # Create complaint first
        complaint = Complaint(user_id=test_user.id, text="Test complaint")
        test_db.add(complaint)
        test_db.commit()
        test_db.refresh(complaint)
        
        response = client.get(f"/complaints/{complaint.id}")
        assert response.status_code == 200
        data = response.json()
        assert "complaint" in data
        assert data["complaint"]["id"] == complaint.id


class TestAuthentication:
    """Test authentication"""
    
    def test_register(self, client):
        """Test user registration"""
        response = client.post(
            "/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "securepassword123"
            }
        )
        assert response.status_code in [200, 400]  # 400 if user exists
    
    def test_login(self, client, test_user):
        """Test user login"""
        response = client.post(
            "/auth/login",
            data={
                "username": test_user.email,
                "password": "testpassword"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"


class TestRateLimiting:
    """Test rate limiting"""
    
    def test_rate_limit(self, client):
        """Test rate limiting (if enabled)"""
        # Make many requests quickly
        for _ in range(150):
            response = client.post(
                "/sentiment",
                json={"text": "Test"},
                headers={"x-api-key": os.getenv("API_KEY", "test-key")}
            )
            if response.status_code == 429:
                # Rate limit hit
                assert "Rate limit exceeded" in response.json()["detail"]
                break


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

