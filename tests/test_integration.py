import json

from src.component import *
import pytest

##10 detection_engine() integration testing

def test_detection_engine_integration_IT01(setup_data):

    response = detection_engine(
        login_data={
            "user_id": "user_001",
            "device_id": "device_001",
            "country": "GB",
            "ip_address": "192.0.2.10",
            "recent_failed_attempts": 0
        }
    )

    assert response["user_id"] == "user_001"
    assert response["risk_score"] == 0
    assert response["risk_level"] == "LOW"
    assert response["decision"] == "ALLOW"
    assert response["reasons"] == []



def test_detection_engine_integration_IT02(setup_data):
    
    response = detection_engine(
        login_data={
            "user_id": "user_001",
            "device_id": "device_001",
            "country": "GB",
            "ip_address": "192.0.2.10",
            "recent_failed_attempts": 0
        }
    )

    assert response["user_id"] == "user_001"
    assert response["risk_score"] == 0
    assert response["risk_level"] == "LOW"
    assert response["decision"] == "ALLOW"
    assert response["reasons"] == []