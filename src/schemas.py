from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress, field_validator
from typing import Literal


## example data coming in for login request
## {
#   "user_id": "user_001",
#   "device_id": "device_001",
#   "country": "GB",
#   "ip_address": "192.0.2.10",
#   "recent_failed_attempts": 0
# }

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    #pattern r"\S" ensures atleast 1 non white space char
    #could potentially make user_id, device_id follow a specfic pattern like user_001 ...
    user_id: str = Field(pattern=r"\S")
    device_id: str = Field(pattern=r"\S")
    #country is 2 uppercase alphabets
    #^ specifies start of string
    #$ specifies end of string
    #combined both prevent matching the pattern within a long string
    #note this still doesnt prevent if a country exists
    country: str = Field(pattern=r"^[A-Z]{2}$")
    ip_address: IPvAnyAddress
    #ge=0, strict=True, only allows int greater than or equal to 0
    recent_failed_attempts: int = Field(ge=0, strict=True)

    @field_validator("ip_address", mode="before")
    @classmethod
    def validate_ip_type(cls, value):
        if not isinstance(value, str):
            raise ValueError("IP address must be a string")
        return value

class LoginResponse():
    pass