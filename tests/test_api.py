import pytest
from fastapi.testclient import TestClient
from src.main import app
import json
import logging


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


def test_API07_required_data_not_available(data_dir, valid_request):
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Required data temporarily unavailable"
    }

def test_API08_invalid_internal_dataset(setup_data, valid_request):
    (setup_data / "user_profiles.json").write_text("{", encoding= "utf-8")
    
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Invalid internal dataset"
    }

#below should all result in http 422 as invalid data
@pytest.mark.parametrize("field, invalid_input",[
                        ("ip_address", 1),
                        ("country", "gb"),
                        ("recent_failed_attempts", -1),
                        ("recent_failed_attempts", True),
                        ("risk_score", 0),
                        ("device_id", "   "),
                        ("user_id", ""),
                        ("ip_address", "999.0.0.1")
                        ])
def test_API09_to_API16(field, invalid_input, valid_request, setup_data):
    valid_request[field] = invalid_input
    response = client.post("/assess-login", json = valid_request)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]

def test_API17(valid_request, setup_data):
    valid_request = {}
            
    response = client.post("/assess-login", json = valid_request)

    assert response.status_code == 422
    expected_fields = {"user_id", "device_id", "country", "ip_address", "recent_failed_attempts"}
    missing_fields = set()
    for error in response.json()["detail"]:
        missing_fields.add(error["loc"][1])

    assert missing_fields == expected_fields

def test_API18_check_loggin_blocklisted_ip(setup_data, valid_request, caplog):
    #caplog captures the logging data generated from the logger
    #I will now check if the messages generated are appropriate

    caplog.set_level(logging.INFO, logger="uvicorn.error.loginsentinel")

    valid_request["ip_address"] = "192.0.2.50" #blocked ip

    response = client.post("/assess-login", json=valid_request)

    assert response.status_code == 200

    assert any(
        record.name == "uvicorn.error.loginsentinel"
        and record.levelno == logging.INFO
        and "decision=BLOCK" in record.getMessage()
        and "risk_level=HIGH" in record.getMessage()
        and "risk_score=100" in record.getMessage()
        for record in caplog.records
    )

    for record in caplog.records:
        if record.name == "uvicorn.error.loginsentinel":
            message = record.getMessage()

            #checking if any confidential data is in the logs
            #to protect user privacy
            assert valid_request["user_id"] not in message
            assert valid_request["device_id"] not in message
            assert valid_request["ip_address"] not in message

def test_API19_unknown_user_id(setup_data, valid_request, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error.loginsentinel")

    valid_request["user_id"] = "user_099" #unknown user id

    response = client.post("/assess-login", json=valid_request)

    assert response.status_code == 404
    assert response.json()["detail"] == "User profile not found"

    assert any(
        record.name == "uvicorn.error.loginsentinel"
        and record.levelno == logging.WARNING
        and "user profile not found" in record.getMessage()
        for record in caplog.records
    )

def test_API20_dataset_unavailable(data_dir, valid_request, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error.loginsentinel")

    #passing data_dir which doesnt have any userprofiles or blocked ip data written
    response = client.post("/assess-login", json=valid_request)

    assert response.status_code == 503
    assert response.json()["detail"] == "Required data temporarily unavailable"

    assert any(
        record.name == "uvicorn.error.loginsentinel"
        and record.levelno == logging.ERROR
        and "dataset unavailable" in record.getMessage()
        for record in caplog.records
    )