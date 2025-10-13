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
    VERIFY_OTP = f"{FlowType.SIGNUP.value}-verify_otp"


class LoginStep(str, Enum):
    VERIFY_OTP = f"{FlowType.LOGIN.value}-verify-otp"


class ResetPasswordStep(str, Enum):
    OTP = f"{FlowType.RESET_PASSWORD.value}-otp_step"
    NEW_PASSWORD = f"{FlowType.RESET_PASSWORD.value}-new_password"


# Union of all possible steps
AuthStep = Optional[Union[SignupStep, LoginStep, ResetPasswordStep]]