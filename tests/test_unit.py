import json

from src.component import *
import pytest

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

def test_non_blocklisted_IPv4():
    blocked_ips = ["192.0.2.50", "192.0.2.38", "198.0.1.49" ]
    user_ip = "192.0.2.51"
    result = check_ip(blocked_ips, user_ip)
    assert result is False

def test_empty_blocklist():
    blocked_ips = []
    user_ip = "192.0.2.50"
    result = check_ip(blocked_ips, user_ip)
    assert result is False

def test_blocklisted_IPv6():
    blocked_ips = ["2001:db8::1"]
    user_ip = "2001:db8::1"
    result = check_ip(blocked_ips, user_ip)
    assert result is True

def test_non_blocklisted_IPv6():
    blocked_ips = ["2001:db8::1"]
    user_ip = "2001:db8::2"
    result = check_ip(blocked_ips, user_ip)
    assert result is False


def test_check_failed_attempts_no_attempts():
    result = check_failed_attempts({"recent_failed_attempts": 0})
    assert result == 0

def test_check_failed_attempts_2_attempts():
    result = check_failed_attempts({"recent_failed_attempts": 2})
    assert result == 2

def test_check_failed_attempts_4_attempts():
    result = check_failed_attempts({"recent_failed_attempts": 4})
    assert result == 4

def test_check_failed_attempts_5_attempts():
    result = check_failed_attempts({"recent_failed_attempts": 5})
    assert result == 5

def test_check_failed_attempts_100_attempts():
    result = check_failed_attempts({"recent_failed_attempts": 100})
    assert result == 100

def test_check_failed_attempts_missing_field():
    with pytest.raises(KeyError):
        check_failed_attempts({})
   
def test_get_user_profile_1st_user_exists():
    testprofiles = load_user_profiles()
    userID = "user_001"
    result = get_user_profile(userID, testprofiles)
    with open("data/user_profiles.json", "r") as file:
        userprofile = json.load(file)[userID]
    assert result == userprofile

def test_get_user_profile_2nd_user_exists():
    testprofiles = load_user_profiles()
    userID = "user_002"
    result = get_user_profile(userID, testprofiles)
    with open("data/user_profiles.json", "r") as file:
        userprofile = json.load(file)[userID]
    assert result == userprofile

def test_get_user_profile_unknown_user():
    testprofiles = load_user_profiles()
    userID = "user_099"
    # user 009 doesnt exist, hence should raise KeyError
    with pytest.raises(KeyError):
        get_user_profile(userID, testprofiles)

def test_empty_user_profile_dictionary():
    testprofiles = {}
    userID = "user_001"
    # empty user_profiles dictionary
    with pytest.raises(KeyError):
        get_user_profile(userID, testprofiles)


# Risk Score Calculation scenarios

#Boundary value analysis
#Known device and country, non-blocklisted IP for every case.

#Low Failed attempts i.e 0,1,2
@pytest.mark.parametrize("failed_attempts", [0,1,2])
def test_calculate_risk_score_low_failed_attempts(failed_attempts):
    score, reasons = calculate_risk_score(
        failed_attempts=failed_attempts,
        device_check=True,
        country_check=True,
        is_ip_blocked=False)
    
    assert score==0 
    assert reasons ==[]


#Multiple failed attempts i.e 3,4
@pytest.mark.parametrize("failed_attempts", [3,4])
def test_calculate_risk_score_multiple_failed_attempts(failed_attempts):
    score, reasons = calculate_risk_score(
        failed_attempts=failed_attempts,
        device_check=True,
        country_check=True,
        is_ip_blocked=False)

    assert score == 20
    assert reasons == [f"Multiple recent failed attempts ({failed_attempts})"]

#Excessive failed attempts i.e 5,6,100
@pytest.mark.parametrize("failed_attempts", [5,6,100])
def test_calculate_risk_score_excessive_failed_attempts(failed_attempts):
    score,reasons = calculate_risk_score(
        failed_attempts=failed_attempts,
        device_check=True,
        country_check=True,
        is_ip_blocked=False)

    assert score == 40
    assert reasons == [f"Excessive recent failed attempts ({failed_attempts})"]



# B. All representative risk combinations
@pytest.mark.parametrize("failed_attempts, attempt_points, attempts_reason", [
                        (0,0, ""),
                        (2,0, ""),
                        (1,0, ""),
                        (3,20,"Multiple recent failed attempts (3)"),
                        (4,20,"Multiple recent failed attempts (4)"),
                        (5,40,"Excessive recent failed attempts (5)")
        ])
@pytest.mark.parametrize("device_check, device_points, device_reason",[
                        (True,0,""),
                        (False,25,"Unrecognised Device")
        ])
@pytest.mark.parametrize("country_check, country_points, country_reason", [
                        (True,0,""),
                        (False,25,"Unrecognised Country")
        ])
@pytest.mark.parametrize("is_ip_blocked, ip_reason", [(True, "Blocked IP address"), (False, "")])
def test_calculate_risk_score__all_combinations(
    failed_attempts,attempt_points, attempts_reason,
    device_check,device_points, device_reason,
    country_check,country_points, country_reason,is_ip_blocked, ip_reason):
    score, reasons = calculate_risk_score(
        failed_attempts,
        device_check,
        country_check,
        is_ip_blocked
    )
    expected_score = attempt_points + device_points + country_points
    expected_reasons = []
    expected_reasons.extend(
        reason for reason in (attempts_reason, device_reason, country_reason, ip_reason)
                if reason
    )

    if is_ip_blocked:
        expected_score = 100

    assert score == expected_score
    assert sorted(reasons) == sorted(expected_reasons)


# C, detection reasons, now covered in the above function


# Risk assessment

#Low Risk
@pytest.mark.parametrize("risk_score", [0,1,28,29])
def test_risk_assessment_low(risk_score):
    risk_level, decision = risk_assessment(risk_score)
    assert risk_level is "LOW"
    assert decision is "ALLOW"

#Medium Risk
@pytest.mark.parametrize("risk_score", [30,31,58,59])
def test_risk_assessment_medium(risk_score):
    risk_level, decision = risk_assessment(risk_score)
    assert risk_level is "MEDIUM"
    assert decision is "MFA"

#High Risk
@pytest.mark.parametrize("risk_score", [60,61,90,100])
def test_risk_assessment_high(risk_score):
    risk_level, decision = risk_assessment(risk_score)
    assert risk_level is "HIGH"
    assert decision is "BLOCK"

#Value Error
@pytest.mark.parametrize("risk_score", [-1,101])
def test_risk_assessment_value_error(risk_score):
    with pytest.raises(ValueError):
        risk_assessment(risk_score)


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    """Give each loader test its own data directory for relative file paths."""
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "data"
    directory.mkdir()
    return directory


# User profiles (UT78–UT81)
def test_load_user_profiles_multiple_users(data_dir):
    profiles = {
        "user_001": {"known_devices": ["device_001"], "known_countries": ["GB"]},
        "user_002": {"known_devices": ["device_002"], "known_countries": ["FR", "DE"]},
    }
    (data_dir / "user_profiles.json").write_text(json.dumps(profiles), encoding="utf-8")

    result = load_user_profiles()

    assert result == profiles


def test_load_user_profiles_empty(data_dir):
    (data_dir / "user_profiles.json").write_text("{}", encoding="utf-8")

    assert load_user_profiles() == {}


def test_load_user_profiles_missing_file(data_dir):
    with pytest.raises(FileNotFoundError):
        load_user_profiles()


def test_load_user_profiles_malformed_json(data_dir):
    (data_dir / "user_profiles.json").write_text('{"user_001":', encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_user_profiles()


# Blocklisted IPs (UT86–UT90)
def test_load_blocked_ips_returns_list(data_dir):
    """Regression test for returning the entire JSON object instead of its IP list."""
    addresses = ["192.0.2.50", "2001:db8::1"]
    contents = json.dumps({"blocked_ips": addresses})
    (data_dir / "blocked_ips.json").write_text(contents, encoding="utf-8")

    result = load_blocked_ips()

    assert isinstance(result, list)
    assert result == addresses


def test_load_blocked_ips_empty(data_dir):
    (data_dir / "blocked_ips.json").write_text('{"blocked_ips": []}', encoding="utf-8")

    assert load_blocked_ips() == []


def test_load_blocked_ips_missing_file(data_dir):
    with pytest.raises(FileNotFoundError):
        load_blocked_ips()


def test_load_blocked_ips_malformed_json(data_dir):
    (data_dir / "blocked_ips.json").write_text('{"blocked_ips": [', encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_blocked_ips()


def test_load_blocked_ips_missing_key(data_dir):
    (data_dir / "blocked_ips.json").write_text("{}", encoding="utf-8")

    with pytest.raises(KeyError, match="blocked_ips"):
        load_blocked_ips()
