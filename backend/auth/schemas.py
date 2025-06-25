from pydantic import BaseModel, Field, EmailStr, model_validator, field_validator, ValidationInfo 
from pydantic_extra_types.phone_numbers import PhoneNumber
from typing import Optional, Union
from .constants import FlowType, AuthStep, ContactType
from datetime import date
from ..users.constants import UserRole

# Simple email and phone validators
class EmailValidator(BaseModel):
    email: EmailStr

class PhoneNumberValidator(BaseModel):
    phone: PhoneNumber

class UserContact(BaseModel):
    contact: str = Field(
        ...,
        title="Contact",
        description="Email or phone number"
    )
    
    contact_type: Optional[ContactType] = Field(
        default=None,
        description="Will be auto-detected from contact"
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
        description="Must include uppercase, lowercase, digit, special character."
    )
    confirm_password: Optional[str] = Field(
        default=None,
        description="Must match password if provided."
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

class UserRequestOtp(UserContact):
    # Only contact
    pass

class OneTimePassword(BaseModel):
    otp_code: str = Field(
        ...,
        min_length=6, 
        max_length=6, 
        title="One Time Password",
        description="The 6 digits OTP sent to the user's contact."
    )

class UserRequestLogin(UserContact, UserPassword):
    # Both contact and password
    pass  

class ChangedPasswords(UserPassword):
    # Only password
    pass

# AuthFlow schema
class AuthFlowPayload(BaseModel):
    flowType: FlowType = Field(..., alias="flow_type") # flowType: "signup"
    contact: UserContact # contact: "um@gma.com"
    step: AuthStep # step: "contact"
    exp: int 
    
    class Config:
        validate_by_name = True
        extra = "forbid"
    
    @field_validator("contact", mode="before")
    def get_contact(cls, value):
        return UserContact(contact=value)

class AuthFlowRequest(AuthFlowPayload):
    pass

class AuthCookies(BaseModel):
    model_config = {"extra": "ignore"}
    
    auth_flow: Union[str, None] = None

class UserCookies(BaseModel):
    model_config = {"extra": "ignore"}
    
    access_token: str
    refresh_token: str

class CurrentUser(BaseModel):
    sub: str
    role: UserRole | None = None
    exp: int