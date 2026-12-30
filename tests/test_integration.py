import json

from src.component import *
import pytest

##10 detection_engine() integration testing

def test_detection_engine_integration_IT01_normal_login(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_001",
                "country": "GB",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 0
            }
    response = detection_engine(
        login_data
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 0
    assert response["risk_level"] == "LOW"
    assert response["decision"] == "ALLOW"
    assert response["reasons"] == []



def test_detection_engine_integration_IT02_unrecognised_device(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_002",
                "country": "GB",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 0
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 25
    assert response["risk_level"] == "LOW"
    assert response["decision"] == "ALLOW"
    assert response["reasons"] == ["Unrecognised Device"]


def test_detection_engine_integration_IT03_unrecognised_country(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_001",
                "country": "FR",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 0
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 25
    assert response["risk_level"] == "LOW"
    assert response["decision"] == "ALLOW"
    assert response["reasons"] == ["Unrecognised Country"]


def test_detection_engine_integration_IT04_both_unrecognised(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_002",
                "country": "FR",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 0
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 50
    assert response["risk_level"] == "MEDIUM"
    assert response["decision"] == "MFA"
    assert sorted(response["reasons"]) == sorted(["Unrecognised Country","Unrecognised Device" ])


def test_detection_engine_integration_IT05_Five_failed_attempts(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_001",
                "country": "GB",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 5
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 40
    assert response["risk_level"] == "MEDIUM"
    assert response["decision"] == "MFA"
    assert sorted(response["reasons"]) == sorted(["Excessive recent failed attempts (5)"])


def test_detection_engine_integration_IT06_Five_failed_attempts_unknown_device(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_002",
                "country": "GB",
                "ip_address": "192.0.2.10",
                "recent_failed_attempts": 5
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 65
    assert response["risk_level"] == "HIGH"
    assert response["decision"] == "BLOCK"
    assert sorted(response["reasons"]) == sorted(["Excessive recent failed attempts (5)", "Unrecognised Device"])


# **Regression coverage.** IT07 checks that the IP lookup uses the list inside the JSON object. IT08 checks that the score override preserves all four reasons (FR11).

def test_detection_engine_integration_IT07_blocklisted_ip(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_001",
                "country": "GB",
                "ip_address": "192.0.2.50",
                "recent_failed_attempts": 0
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 100
    assert response["risk_level"] == "HIGH"
    assert response["decision"] == "BLOCK"
    assert sorted(response["reasons"]) == sorted(["Blocked IP address"])

def test_detection_engine_integration_IT08_blocklisted_ip_and_all_other_risks(setup_data):
    login_data={
                "user_id": "user_001",
                "device_id": "device_002",
                "country": "FR",
                "ip_address": "192.0.2.50",
                "recent_failed_attempts": 5
            }
    
    response = detection_engine(
        login_data    
    )

    assert response["user_id"] == login_data["user_id"]
    assert response["risk_score"] == 100
    assert response["risk_level"] == "HIGH"
    assert response["decision"] == "BLOCK"
    assert sorted(response["reasons"]) == sorted(["Blocked IP address",
                                                  "Unrecognised Country",
                                                  "Unrecognised Device",
                                                  "Excessive recent failed attempts (5)"
                                                  ])


##IT09 Unknown User id, i.e not listed in user profiles
## note the get_user_profile() assumes that the user_id exists
## I need to add validation there and deal with that
## hence this should generate a KeyError

def test_detection_engine_integration_IT09_unknown_user(setup_data):
    login_data={
                    "user_id": "user_099",
                    "device_id": "device_001",
                    "country": "GB",
                    "ip_address": "192.0.2.10",
                    "recent_failed_attempts": 0
                }
    with pytest.raises(UserNotFoundError):
        detection_engine(login_data)


def test_detection_engine_integration_IT10_missing_user_profiles(setup_data):
    (setup_data / "user_profiles.json").unlink()
    login_data={
                        "user_id": "user_001",
                        "device_id": "device_001",
                        "country": "GB",
                        "ip_address": "192.0.2.10",
                        "recent_failed_attempts": 0
                    }
    with pytest.raises(DataUnavailableError):
        detection_engine(login_data)

def test_detection_engine_integration_IT10_missing_blocked_ips(setup_data):
    (setup_data / "blocked_ips.json").unlink()
    login_data={
                        "user_id": "user_001",
                        "device_id": "device_001",
                        "country": "GB",
                        "ip_address": "192.0.2.10",
                        "recent_failed_attempts": 0
                    }
    with pytest.raises(DataUnavailableError):
        detection_engine(login_data)


def test_detection_engine_integration_IT11_incomplete_JSON_object(setup_data):
    (setup_data / "user_profiles.json").write_text("{", encoding="utf-8")
    login_data={
                        "user_id": "user_001",
                        "device_id": "device_001",
                        "country": "GB",
                        "ip_address": "192.0.2.10",
                        "recent_failed_attempts": 0
                    }
    with pytest.raises(InvalidDataError):
       detection_engine(login_data)