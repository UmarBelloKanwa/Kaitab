from pydantic import BaseModel, Field, EmailStr, model_validator
from pydantic_extra_types.phone_numbers import PhoneNumber
from typing import Optional, Literal
from enum import Enum
import uuid


# Contact type enumeration
class ContactType(str, Enum):
    EMAIL = "email"
    PHONE = "phone"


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

    # Detect contact type from contact string
    @model_validator(mode="before")
    def detect_contact_type(cls, data):
        contact = data.get("contact")
        if not contact:
            raise ValueError("Contact is required.")

        try:
            PhoneNumberValidator(phone=contact)
            data["contact_type"] = ContactType.PHONE.value
        except Exception:
            try:
                EmailValidator(email=contact)
                data["contact_type"] = ContactType.EMAIL.value
            except Exception:
                raise ValueError("Contact must be a valid email or phone number.")

        return data

class UserPassword(BaseModel):
    password: str = Field(
        ...,
        min_length=12,
        max_length=16,
        description="Must include uppercase, lowercase, digit, special character."
    )

    confirm_password: Optional[str] = Field(
        default=None,
        description="Must match password if provided."
    )

    # Validate password rules and confirm_password
    @model_validator(mode="before")
    def validate_password(cls, data):
        password = data.get("password")
        confirm = data.get("confirm_password")

        if not password:
            raise ValueError("Password is required.")

        # Strength rules
        if len(password) < 12 or len(password) > 16:
            raise ValueError("Password must be 12–16 characters long.")
        if not any(c.islower() for c in password):
            raise ValueError("Password must include a lowercase letter.")
        if not any(c.isupper() for c in password):
            raise ValueError("Password must include an uppercase letter.")
        if not any(c.isdigit() for c in password):
            raise ValueError("Password must include a digit.")
        if not any(c in "@$!%*?&" for c in password):
            raise ValueError("Password must include a special character (@$!%*?&).")

        # Confirm match (if provided)
        if confirm is not None and confirm != password:
            raise ValueError("Confirm password does not match password.")

        # Auto-set confirm_password if not provided
        if confirm is None:
            data["confirm_password"] = password

        return data
 
# Your main user credentials model
class UserCreate(UserContact, UserPassword):
   pass

class UserRequestOtp(BaseModel):
    public_id: uuid.UUID = Field(
        ...,
        title="User UUID",
        description="The UUID of the user to whom the OTP was sent."
    )
    contact: str = Field(
        ...,
        title="User ID",
        description="The contact of the user to whom the OTP was sent."
    
    )
    contact_type: Literal["email", "phone"] | ContactType

class OneTimePassword(UserRequestOtp):
    otp_code: str = Field(
        ...,
        min_length=6, max_length=6, 
        title="One Time Password",
        description="The 6 digits OTP sent to the user's contact."
    )

class UserRequestLogin(UserCreate):
    # Both contact and password
    pass  

class ChangedPasswords(UserPassword):
    # Only password
    pass