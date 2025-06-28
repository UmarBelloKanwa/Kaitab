from enum import Enum
from typing import Optional, Union, Literal

class ContactType(str, Enum):
    EMAIL = 'email'
    PHONE = 'phone'

class FlowType(str, Enum):
    SIGNUP = 'signup'
    LOGIN = 'login'
    FORGOT_PASSWORD = 'forgot_password'

class SignupStep(str, Enum):
    PASSWORD = 'password'
    OTP = 'otp_step'

class LoginStep(str, Enum):
    PASSWORD = 'password'

class ForgotPasswordStep(str, Enum):
    OTP = 'otp_step'
    NEW_PASSWORD = 'new_password'

# Union of all possible steps
AuthStep = Optional[Union[SignupStep, LoginStep, ForgotPasswordStep]]

IsPropileCompleted = Literal[
    "false", # if there are no full_name, date of birth and professions 
    "yet", # if there are full_name, date of birth and professions, but no interests
    "true" # if there are all of the above
] 