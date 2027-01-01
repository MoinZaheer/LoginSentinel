import json
import re
from ipaddress import ip_address

class UserNotFoundError(LookupError):
    """ User does not exist """

class DataUnavailableError(RuntimeError):
    """ Required file cannot be accessed """

class InvalidDataError(ValueError):
    """ File contents are invalid """


def detection_engine(login_data : dict) -> dict: 
    profiles = load_user_profiles()
    blocked_ips = load_blocked_ips()
    
    user_profile = get_user_profile(login_data["user_id"], profiles)
    failed_attempts = check_failed_attempts(login_data)
    device_check = check_device(user_profile["known_devices"], login_data["device_id"])
    country_check = check_country(user_profile["known_countries"], login_data["country"])#True means country listed
    is_ip_blocked = check_ip(blocked_ips, login_data["ip_address"]) #True means blocked, #False means not blocked

    #now using all the check calculate the risk factor
    risk_score, reasons = calculate_risk_score(failed_attempts, device_check, country_check, is_ip_blocked)

    risk_level, decision = risk_assessment(risk_score) 

    response = {
        "user_id": login_data["user_id"],
        "risk_score": risk_score,
        "risk_level": risk_level,
        "decision": decision,
        "reasons": reasons
    }

    return response


#reusable hleper function to reject duplicate keys in user_profiles.json
#before loading it into python
def _reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise InvalidDataError("Duplicate key in JSON dataset")

        result[key] = value

    return result

#reusable helper json loading function for error handling
def _load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            #object_pairs_hook lets us access the dictionary in JSON
            return json.load(file, object_pairs_hook=_reject_duplicate_keys) 
    except OSError as error:
        raise DataUnavailableError(
            f"Unable to access file: {path}"
        ) from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise InvalidDataError(
            f"Invalid JSON or encoding in file: {path}"
        ) from error



def load_user_profiles():
    profiles = _load_json("data/user_profiles.json")
    validate_user_profiles(profiles)
    return profiles

def validate_user_profiles(profiles):
     # now i need to validate the structure of the returned data in profiles
        
    #1. checking if profiles is a dictionary
    if not isinstance(profiles, dict):
        raise InvalidDataError("User profiles must be a dictionary")

    for user_id, profile in profiles.items():
    #2. checking if user_id is non-empty string
        if not isinstance(user_id, str) or not (user_id.strip()):
            raise InvalidDataError("Invalid userID")
    #3. checking if the individual user profile is a dictionary
        if not isinstance(profile, dict):
            raise InvalidDataError(f"Invalid user: {user_id} profile")
    #4. check devices and countries
        #using .get(key) instead of [key] is better as it returns None if the key doesnt exist instead of a KeyError
        devices = profile.get("known_devices")
        countries = profile.get("known_countries")
        if not isinstance(devices, list):
            raise InvalidDataError(f"Invalid devices list for user: {user_id}")
        if not isinstance(countries, list):
            raise InvalidDataError(f"Invalid countries list for user: {user_id}")    
        
        for device in devices:
            if not isinstance(device, str) or not(device.strip()):
                raise InvalidDataError("Invalid device ID")

        #each country has to be:
        # a string, 2 char, uppercase, english alphabets
        # i will use re.fullmatch to check the exact format expected
        for country in countries:
            if not isinstance(country, str) or not re.fullmatch("[A-Z]{2}", country):
                raise InvalidDataError("Invalid country ID")

def validate_blocked_ips(blocked_ips):
    #1. check if the root object is dictionary
    if not isinstance(blocked_ips, dict):
        raise InvalidDataError("Blocked IP data must be a dictionary")
    #2. check if the blocked_ips key corresponds to a list value
    blocked_ips_list = blocked_ips.get("blocked_ips")
    if not isinstance(blocked_ips_list, list):
        raise InvalidDataError("Blocked IP list not found")
    #3. validate the individual ips in the list
    normalised_ips = []
    for ip in blocked_ips_list:
        if not isinstance(ip, str) or not(ip.strip()):
            raise InvalidDataError("IP address must be a non-empty string")
        try:
            #ip_address() raises a ValueError on invalid ip
            #note even singular integers like 1 are valid ip
            #normalised to "0.0.0.1"
            
            #normalise ip addresses here
            normalised_ip= str(ip_address(ip))
            normalised_ips.append(normalised_ip)
        except ValueError as error:
            raise InvalidDataError("Invalid IP address in blocklist") from error

    
    #return normalised blocked_list
    return normalised_ips           

def load_blocked_ips():
    blocked_ips = (_load_json("data/blocked_ips.json"))
    
    return validate_blocked_ips(blocked_ips)


def get_user_profile(user, profiles):
    try:
        return profiles[user]
    except KeyError as error:
        raise UserNotFoundError("User profile does not exist") from error


def check_failed_attempts(login_data):
    failed_attempts = login_data["recent_failed_attempts"]
    return failed_attempts

def check_device(devices, device_id):
    if device_id in devices:
        return True
    else:
        return False
    

def check_country(countries, user_country):
    if user_country in countries:
        return True
    else:
        return False


def check_ip(blocked_ips, user_ip):
    #normalise ip before comparison
    if str(ip_address(user_ip)) in blocked_ips:
        return True
    else: 
        return False

def calculate_risk_score(failed_attempts, device_check, country_check, is_ip_blocked):
    score = 0
    reasons = []
    
    if not country_check: #True means country listed
        score += 25
        reasons.append("Unrecognised Country")
    if not device_check: #True means device listed
        score += 25
        reasons.append("Unrecognised Device")
    if 3 <= failed_attempts <=4:
        score += 20
        reasons.append(
            f"Multiple recent failed attempts ({failed_attempts})"
        )
    elif failed_attempts >=5:
        score +=40
        reasons.append(f"Excessive recent failed attempts ({failed_attempts})")

    if is_ip_blocked:
        score = 100
        reasons.append("Blocked IP address")
        #max score (100)


    return score, reasons


def risk_assessment(risk_score):

    if 0<= risk_score <=29:
        return "LOW", "ALLOW"
    elif 30<= risk_score <=59:
        return "MEDIUM", "MFA"
    elif 60<=risk_score <=100:
        return "HIGH", "BLOCK"
    else:
        raise ValueError("Risk score must be between 0 and 100")
        #to prevent a type error on function call

    