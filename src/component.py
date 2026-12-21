import json

def process_value(value):
    """
    Placeholder component function.

    Replace this with your own component logic based on your chosen software system.
    Your final component should include meaningful decision-making or processing logic.
    """
    return value


def detection_engine(login_data, value):
    profiles = load_user_profiles()
    blocked_ips = load_blocked_ips()
    # validate user info coming in
    # will later implement validation using Pydantic
    # skip for now
    user_profile = get_user_profile(login_data["user_id"], profiles)
    
    return value  
    


def load_user_profiles():
    with open("data/user_profiles.json", "r") as file:
        return json.load(file)


def load_blocked_ips():
    with open("data/user_profiles.json", "r") as file:
        return json.load(file)


def get_user_profile(user, profiles):
    return profiles[user]



