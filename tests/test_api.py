import pytest
from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)

@pytest.fixture
def valid_request():
    return {
        "user_id": "user_001",
        "device_id": "device_001",
        "country": "GB",
        "ip_address": "192.0.2.10",
        "recent_failed_attempts": 0
    }

def test_API01_get_default_check():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "service": "LoginSentinel",
        "version": "1.0.0",
        "description": "Suspicious login detection and risk assessment API"
    }

def test_API02_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_API03_normal_request(setup_data, valid_request):
    request = valid_request
    response = client.post("/assess-login", json = request)

    assert response.status_code == 200
    assert response.json() == {
        "user_id": "user_001",
        "risk_score": 0,
        "risk_level": "LOW",
        "decision": "ALLOW",
        "reasons": []
    }

def test_API04_5_failed_attempts(setup_data, valid_request):
    valid_request ["recent_failed_attempts"] = 5
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 200
    assert response.json() == {
        "user_id": "user_001",
        "risk_score": 40,
        "risk_level": "MEDIUM",
        "decision": "MFA",
        "reasons": ["Excessive recent failed attempts (5)"]
    }

def test_API05_blocked_ip(setup_data, valid_request):
    valid_request["ip_address"] = "192.0.2.50"
        
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 200
    assert response.json() == {
        "user_id": "user_001",
        "risk_score": 100,
        "risk_level": "HIGH",
        "decision": "BLOCK",
        "reasons": ["Blocked IP address"]
    }

def test_API06_user_profile_not_found(setup_data, valid_request):
    valid_request["user_id"] = "user_099"
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 404
    assert response.json() == {
        "detail": "User profile not found"
    }

