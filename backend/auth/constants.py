from enum import Enum
from typing import Optional, Union

class ContactType(str, Enum):
    EMAIL = 'email'
    PHONE = 'phone'

class FlowType(str, Enum):
    SIGNUP = 'signup'
    LOGIN = 'login'
    FORGOT_PASSWORD = 'forgot-password'

class SignupStep(str, Enum):
    CONTACT = 'contact_step'
    PASSWORD = 'password_step'
    OTP = 'otp_step'
    USER_INFO = 'user_info_step'

class LoginStep(str, Enum):
    CONTACT = 'contact_step'
    PASSWORD = 'password_step'

class ForgotPasswordStep(str, Enum):
    CONTACT = 'contact_step'
    OTP = 'otp_step'
    NEW_PASSWORD = 'new_password_step'

# Union of all possible steps
AuthStep = Optional[Union[SignupStep, LoginStep, ForgotPasswordStep]]