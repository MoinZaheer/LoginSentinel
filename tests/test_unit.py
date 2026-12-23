from src.component import *

def test_recognised_device():
    devices = ["device_001", "device_002"]
    device_id = "device_001"

    result = check_device(devices, device_id)

    assert result is True

def test_unrecognised_device():
    devices = ["device_001", "device_002"]
    device_id = "device_003"

    result = check_device(devices, device_id)

    assert result is False

def test_empty_device_list():
    devices = []
    device_id = "device_003"

    result = check_device(devices, device_id)

    assert result is False

def test_recognised_country():
    countries = ["GB", "FR", "DE"]
    user_country = "GB"
    result = check_country(countries, user_country)
    assert result is True

def test_unrecognised_country():
    countries = ["GB", "FR", "DE"]
    user_country = "IN"
    result = check_country(countries, user_country)
    assert result is False

def test_empty_country_list():
    countries = []
    user_country = "IN"
    result = check_country(countries, user_country)
    assert result is False

def test_blocklisted_IPv4():
    blocked_ips = ["192.0.2.50", "192.0.2.38", "198.0.1.49" ]
    user_ip = "192.0.2.50"
    result = check_ip(blocked_ips, user_ip)
    assert result is True
    