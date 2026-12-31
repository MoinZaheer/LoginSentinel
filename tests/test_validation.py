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
            "user_001": None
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
def test_UT104_countries_loIrcase_code ():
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
                        "known_countries": [1]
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

def test_UT108_root_is_list():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips([])

def test_UT109_missing_blocklist():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({})

def test_UT110_null_blocklist():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : None
        })
def test_UT111_string_instead_of_list():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : ""
        })
def test_UT112_integer_in_list():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : [1]
        })
def test_UT113_none_in_list():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : [None]
        })
def test_UT114_empty_ip_string():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : [""]
        })
def test_UT115_invalid_ip4_address():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : ["999.0.2.50"]
        })
def test_UT116_invalid_ipv6_address():
    with pytest.raises(InvalidDataError):
        validate_blocked_ips({
            "blocked_ips" : ["2001:::1"]
        })
def test_UT117_valid_ipv4_address():
    normalised_ip_list = validate_blocked_ips({
            "blocked_ips" : ["192.0.2.50"]
        })
    assert normalised_ip_list == ["192.0.2.50"]
def test_UT118_valid_ipv6_address():
    normalised_ip_list = validate_blocked_ips({
            "blocked_ips" : ["2001:0db8:0:0:0:0:0:1"]
        })
    #note the function should normalise the ip before saving hence it should match the normalised ip below
    assert normalised_ip_list == ["2001:db8::1"]
def test_UT119_mixed_ipv4_ipv6():
    normalised_ip_list = validate_blocked_ips({
            "blocked_ips" : ["192.0.2.50", "2001:0DB8::1"]
        })
    assert normalised_ip_list == ["192.0.2.50", "2001:db8::1"]
def test_UT120_empty_blocklist():
    normalised_ip_list = validate_blocked_ips({
            "blocked_ips" : []
        })
    assert normalised_ip_list == []

#now I need to test if the orignial data before normalisation
#Ire to contain a non-nornalised ip in the blocked_ips list
#if I try to check_ip(login_data) with a normalised version
# or non normalised version what would happen

#in this case after normalisation both are technically the same
#note i added normalisation in check_ip as well earlier
#so should pass both cases
@pytest.mark.parametrize("stored_ip, user_ip",[
    ("2001:0db8:0000:0000:0000:0000:0000:0001", "2001:db8::1"),
    ("2001:db8::1", "2001:0db8:0000:0000:0000:0000:0000:0001")
])
def test_UT121_equivalent_ipv6_addresses(stored_ip,user_ip):
    blocked_ip_list = validate_blocked_ips({"blocked_ips": [stored_ip]})
    result = check_ip(blocked_ip_list, user_ip)
    assert result is True


#identified an error in the detection engine, where if the user profiles data set contains
#duplicate user ids
#python's default JSON decoder silently retains the last occurence of the duplicate key
# writing test case below to check what happens in the pipeline
# note covereage is set to 95%
def test_UT122_duplicate_user_ids(data_dir):
    duplicate_profiles = """
    {
        "user_001": {
            "known_devices": ["device_001"],
            "known_countries": ["GB"]
        },
        "user_001": {
            "known_devices": ["device_002"],
            "known_countries": ["GB"]
        }
    }
    """

    (data_dir / "user_profiles.json").write_text(
        duplicate_profiles, encoding="utf-8"
    )

    with pytest.raises(InvalidDataError):
        load_user_profiles()
