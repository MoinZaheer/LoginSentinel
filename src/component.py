import json

def process_value(value):
    """
    Placeholder component function.

    Replace this with your own component logic based on your chosen software system.
    Your final component should include meaningful decision-making or processing logic.
    """
    return value


def detection_engine(login_data = {
                                    "user_id": "user_001",
                                    "device_id": "device_002",
                                    "country": "GB",
                                    "ip_address": "192.0.2.10",
                                    "recent_failed_attempts": 5
                                } 
                     ):
    profiles = load_user_profiles()
    blocked_ips = load_blocked_ips()
    # validate user info coming in
    # will later implement validation using Pydantic
    # skip for now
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

    


def load_user_profiles():
    with open("data/user_profiles.json", "r") as file:
        return json.load(file)


def load_blocked_ips():
    with open("data/blocked_ips.json", "r") as file:
        return json.load(file)["blocked_ips"]


def get_user_profile(user, profiles):
    #currently assumes that the user id exists, need to add validation, and check if new user for example
    return profiles[user]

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
    if user_ip in blocked_ips:
        return True
    else: 
        return False

def calculate_risk_score(failed_attempts, device_check, country_check, is_ip_blocked):
    score = 0
    reasons = []
    if is_ip_blocked:
        score = 100
        reasons.append("Blocked IP address")
        return score, reasons
        #if ip is blocked no need to check anything else
        #max score (100)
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
        reasons.append(f"Excessive recent failed login attempts ({failed_attempts})")
    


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

    