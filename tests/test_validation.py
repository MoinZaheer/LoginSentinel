import pytest

from src.component import *

def test_UT93_root_is_list():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles= [])

def test_UT94_empty_user_id():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles={
            "": {
                "known_devices": ["device_001"],
                "known_countries": ["GB"]
            }
        })    

def test_UT95_whitespace_only_user_id():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles={
            "   ": {
                "known_devices": ["device_001"],
                "known_countries": ["GB"]
            }
        })

def test_UT96_null_profile():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles={
            "user_001": {None}
        })

def test_UT97_missing_devices():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_countries": ["GB"]
                    }
                    })
def test_UT98_missing_countries():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"]
                    }
                        })
def test_UT99_devices_supplied_as_string():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": "device_001",
                        "known_countries": ["GB"]
                    }
                        })

def test_UT100_numeric_device_id():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": [1],
                        "known_countries": ["GB"]
                    }
                        })
def test_UT101_empty_device_id():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": [""],
                        "known_countries": ["GB"]
                    }
                        })

def test_UT102_countries_supplied_as_string ():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"],
                        "known_countries": "GB"
                    }
                        })
def test_UT103_countries_three_letter_code ():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"],
                        "known_countries": ["GBR"]
                    }
                        })
def test_UT104_countries_lowercase_code ():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"],
                        "known_countries": ["gb"]
                    }
                        })
def test_UT105_countries_numeric_code ():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"],
                        "known_countries": ["1"]
                    }
                        })
def test_UT106_invalid_second_profile ():
    with pytest.raises(InvalidDataError):
        validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": ["device_001"],
                        "known_countries": ["GB"]
                    },
                    "user_002": None
                        })
def test_UT107_new_user_with_no_login_history ():
    
    result = validate_user_profiles(profiles = {
                    "user_001": {
                        "known_devices": [],
                        "known_countries": []
                    }
                        })
    assert result is None