from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    model_validator,
    field_validator,
    ValidationInfo,
)
from pydantic_extra_types.phone_numbers import PhoneNumber
from typing import Optional, Union
from .constants import FlowType, AuthStep, ContactType
from datetime import date
from ..users.schemas import UserInfo
from ..topics.schemas import AddTopic
import uuid


# Simple email and phone validators
class EmailValidator(BaseModel):
    email: EmailStr


class UserEmail(BaseModel):
    email: str = Field(..., title="email", description="Email address")

    @field_validator("email", mode="before")
    @classmethod
    def validate_contact(cls, v: str) -> str:
        try:
            EmailValidator(email=v)
            return v
        except Exception:
            raise ValueError("Invalid email address")


class PhoneNumberValidator(BaseModel):
    phone: PhoneNumber


class UserContact(BaseModel):
    contact: str = Field(..., title="Contact", description="Email or phone number")

    contact_type: Optional[ContactType] = Field(
        default=None, description="Will be auto-detected from contact"
    )

    @field_validator("contact", mode="before")
    @classmethod
    def validate_contact(cls, v: str) -> str:
        try:
            PhoneNumberValidator(phone=PhoneNumber(v))
            return v
        except Exception:
            try:
                EmailValidator(email=v)
                return v
            except Exception:
                raise ValueError("Contact must be a valid email or phone number.")

    @field_validator("contact_type")
    @classmethod
    def set_contact_type(cls, contact_type: Optional[str], info: ValidationInfo):
        contact = info.data.get("contact")
        if not contact:
            raise ValueError("Contact is required to determine contact_type.")

        # Determine actual contact type using validators
        try:
            PhoneNumberValidator(phone=PhoneNumber(contact))
            actual_type = ContactType.PHONE
        except Exception:
            try:
                EmailValidator(email=contact)
                actual_type = ContactType.EMAIL
            except Exception:
                raise ValueError("Contact must be a valid email or phone number.")

        # If contact_type is provided, ensure it matches the actual contact type
        if contact_type:
            try:
                user_type = ContactType(contact_type)
            except ValueError:
                raise ValueError(f"Invalid contact_type '{contact_type}'")

            if user_type != actual_type:
                raise ValueError(
                    f"Provided contact type '{user_type.value}' does not match the actual contact format ({actual_type.value})."
                )
            return user_type

        # Otherwise, infer and return the correct contact_type
        return actual_type


class UserPassword(BaseModel):
    password: str = Field(
        ...,
        min_length=8,
        max_length=16,
        description="Must include uppercase, lowercase, digit, special character.",
    )
    confirm_password: Optional[str] = Field(
        default=None, description="Must match password if provided."
    )

    # Validate password field only
    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, password: str):
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if not any(c.islower() for c in password):
            raise ValueError("Password must include a lowercase letter.")
        if not any(c.isupper() for c in password):
            raise ValueError("Password must include an uppercase letter.")
        if not any(c.isdigit() for c in password):
            raise ValueError("Password must include a digit.")
        if not any(not c.isalnum() for c in password):
            raise ValueError("Password must include a special character.")
        return password

    # Validate both fields together
    @field_validator("confirm_password")
    @classmethod
    def check_confirm_password(cls, confirm: str, info: ValidationInfo):
        password = info.data.get("password")
        if confirm is not None and confirm != password:
            raise ValueError("Confirm password does not match password.")
        return confirm

class LoginUser(UserPassword, UserEmail) :
    pass


class PreUserCreate(
    # AddTopic, 
    UserInfo, 
    LoginUser
):
    pass


class UserInCreate(
    # AddTopic, 
    UserInfo, 
    UserEmail
):
    hashed_password: str

class OneTimePassword(BaseModel):
    otp_code: str = Field(
        ...,
        min_length=6,
        max_length=6,
        title="One Time Password",
        description="The 6 digits OTP sent to the user's contact.",
    )

class UserCreate(OneTimePassword, PreUserCreate):
    pass

class UserRequestOtp(UserContact):
    # Only contact
    pass


class UserRequestLogin(BaseModel):
    password: str


class ChangedPasswords(UserPassword):
    # Only password
    pass


# AuthFlow schema
class AuthFlowPayload(BaseModel):
    flowType: FlowType = Field(..., alias="flow_type")  # flowType: "signup"
    sub: str
    current_step: AuthStep = Field(..., alias="next_step") 
    exp: int

    class Config:
        validate_by_name = True
        extra = "forbid"

class AuthFlowRequest(AuthFlowPayload):
    pass


class AuthCookies(BaseModel):
    model_config = {"extra": "ignore"}

    auth_flow: Union[str, None] = None
    refresh_token: Union[str, None] = None


class UserCookies(BaseModel):
    model_config = {"extra": "ignore"}

    access_token: Optional[str] = None
    refresh_token: Optional[str] = None


class CurrentUser(BaseModel):
    model_config = {"extra": "forbid"}
    sub: uuid.UUID
    exp: int

