import json

from src.component import *
import pytest

##10 detection_engine() integration testing

def test_detection_engine_integration_IT01(data_dir):
    (data_dir / "user_profiles.json").write_text(
        '''{
        "user_001": {"known_devices": ["device_001"], "known_countries": ["GB"]},
        "user_002": {"known_devices": ["device_002"], "known_countries": ["FR"]}}
        ''',
        encoding="utf-8",
    )

    (data_dir / "blocked_ips.json").write_text(
        '''
        {
        "blocked_ips" : ["192.0.2.50"]
        }
        ''',
        encoding= "utf-8"

    )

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



def test_detection_engine_integration_IT02(data_dir):
    (data_dir / "user_profiles.json").write_text(
        '''{
        "user_001": {"known_devices": ["device_001"], "known_countries": ["GB"]},
        "user_002": {"known_devices": ["device_002"], "known_countries": ["FR"]}}
        ''',
        encoding="utf-8",
    )

    (data_dir / "blocked_ips.json").write_text(
        '''
        {
        "blocked_ips" : ["192.0.2.50"]
        }
        ''',
        encoding= "utf-8"

    )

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