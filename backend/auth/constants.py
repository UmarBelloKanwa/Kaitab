from enum import Enum
from typing import Optional, Union

class ContactType(str, Enum):
    EMAIL = 'email'
    PHONE = 'phone'

class FlowType(str, Enum):
    SIGNUP = 'signup'
    LOGIN = 'login'
    FORGOT_PASSWORD = 'forgot_password'

class SignupStep(str, Enum):
    CONTACT = 'user_contact'
    PASSWORD = 'password'
    OTP = 'otp_step'
    USER_INFO = 'user_info'

class LoginStep(str, Enum):
    CONTACT = 'user_contact'
    PASSWORD = 'password'

class ForgotPasswordStep(str, Enum):
    CONTACT = 'user_contact'
    OTP = 'otp_step'
    NEW_PASSWORD = 'new_password'

# Union of all possible steps
AuthStep = Optional[Union[SignupStep, LoginStep, ForgotPasswordStep]]

class UserRole(str, Enum):
    AUTHOR = "author"
    STUDENT = "student"
    LEARNER = "learner"
    EDUCATOR = "educator"