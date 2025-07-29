from enum import Enum
from typing import Optional, Union, Literal


class ContactType(str, Enum):
    EMAIL = "email"
    PHONE = "phone"


class FlowType(str, Enum):
    SIGNUP = "signup"
    LOGIN = "login"
    RESET_PASSWORD = "reset_password"


class SignupStep(str, Enum):
    PASSWORD = f"{FlowType.SIGNUP.value}-password"
    OTP = f"{FlowType.SIGNUP.value}-otp_step"


class LoginStep(str, Enum):
    PASSWORD = f"{FlowType.LOGIN.value}-password"


class ResetPasswordStep(str, Enum):
    OTP = f"{FlowType.RESET_PASSWORD.value}-otp_step"
    NEW_PASSWORD = f"{FlowType.RESET_PASSWORD.value}-new_password"


# Union of all possible steps
AuthStep = Optional[Union[SignupStep, LoginStep, ResetPasswordStep]]

IsProfileCompleted = Literal[
    "false",  # if there are no full_name, date of birth and professions
    "yet",  # if there are full_name, date of birth and professions, but no topics
    "true",  # if there are all of the above
]
