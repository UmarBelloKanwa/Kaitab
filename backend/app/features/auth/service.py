import uuid
from sqlmodel import Session, select, update
from fastapi import HTTPException, status, BackgroundTasks
from .schemas import (
    UserCreate,
    OneTimePassword,
    AuthCookies,
    AuthFlowPayload,
    UserContact,
    ChangedPasswords,
    UserRequestLogin,
    UserEmail,
    LoginUser,
    PreUserCreate,
    CurrentUser,
    UserInCreate
)
from .models import RefreshToken
from ..users.models import User
from . import utils
from app.core.exceptions import BaseAppException
from . import exceptions
from typing import Optional
from .utils import decode_auth_flow_jwt, REFRESH_TOKEN_EXPIRE_DAYS 
from .constants import FlowType, SignupStep, LoginStep, ResetPasswordStep
from ..users.service import UserService
from ..mail.service import MailService
from datetime import datetime, timedelta


class AuthService:
    def __init__(self, session: Session, auth_cookies: Optional[AuthCookies]):
        self.session = session
        self.cookies = auth_cookies
        
    async def login_by_email(self, email: str, background_tasks: BackgroundTasks, cookie_domain=None):
        statement = select(User).where(User.contact == email)
        user = self.session.exec(statement)
        user = user.first()

        if not user:
            raise HTTPException(status_code=400, detail="Incorrect email, no user found with it.")

        num_otp = utils.store_otp(of="login", sub=str(user.public_id))
        
        background_tasks.add_task(
            MailService.send_verify_otp_email,
            user.contact, 
            "Feedple Login OTP",
            num_otp
        )
        print(f"✅ OTP sent to {user.contact}: {num_otp}")

        return utils.create_auth_flow_token(
            payload={
                "flow_type": FlowType.LOGIN,
                "sub": str(user.public_id),
                "next_step": LoginStep.VERIFY_OTP,
            },
            domain=cookie_domain,
        )
    
    def verify_login_otp(
            self, 
            otp: OneTimePassword, 
            user_agent: str | None = None,
            ip_address: str | None = None,
            cookie_domain=None,
    ):
        if not self.cookies or not self.cookies.auth_flow:
            raise exceptions.SESSION_NOT_FOUND_EXCEPTION

        auth_flow: AuthFlowPayload = decode_auth_flow_jwt(self.cookies.auth_flow)
        if (
            auth_flow.flowType is not FlowType.LOGIN
            or auth_flow.current_step is not LoginStep.VERIFY_OTP
        ):
            raise exceptions.INVALID_AUTH_STEP_EXCEPTION
        
        user_statement = select(User).where(User.public_id == auth_flow.sub)  # of user
        user = self.session.exec(user_statement).first()

        if user is None:
            raise ValueError("User not found.")
        
    
        try:
            utils.verify_otp(of="login", sub=str(user.public_id), code=otp.otp_code)
        except Exception as e:
            raise BaseAppException(
                message="Invalid OTP, check again",
                errors=[
                    {
                        "field": "otp",
                        "message": f"{str(e)}",
                    }
                ],
            )
                
        access_token = utils.create_access_token(
            subject=user.public_id,
            domain=cookie_domain,
        )
        refresh_token = self.create_refresh_token(
            user_public_id=user.public_id,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        ) #utils.create_refresh_token(subject=user.public_id)

        return (user, access_token, refresh_token)
        
    def login(
        self, 
        credls: LoginUser,
        user_agent: str | None = None,
        ip_address: str | None = None,
        cookie_domain=None,
    ):
        user_statement = select(User).where(User.contact == credls.email)  # of user
        user = self.session.exec(user_statement).first()

        if user is None:  # No user with the contact
            raise BaseAppException(
                message="An error occurred",
                errors=[
                    {
                        "field": "password",
                        "message": f"Incorrect email address or password",
                    }
                ],
            )

        if not utils.verify_password(credls.password, user.hashed_password):
            raise BaseAppException(
                message="An error occurred",
                errors=[
                    {
                        "field": "password",
                        "message": "Incorrect password, check and try again",
                    }
                ],
            )

        access_token = utils.create_access_token(
            subject=user.public_id,
            domain=cookie_domain,
        )

        refresh_token = self.create_refresh_token(
            user_public_id=user.public_id,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        ) #utils.create_refresh_token(subject=user.public_id)
        
        return (user, access_token, refresh_token)
  

    async def signup(self, data: PreUserCreate, background_tasks: BackgroundTasks, cookie_domain=None):
        statement = select(User).where(User.contact == data.email)
        existing_user = self.session.exec(statement).first()

        if existing_user:
            raise ValueError("User already with your email already existed, please login")

        num_otp = utils.store_otp(of="signup", sub=data.email)

        background_tasks.add_task(
            MailService.send_verify_otp_email,
            data.email, 
            "Verify Your Feedple Account",
            num_otp
        )

        print("Send OTP to:", data.email, num_otp)

        return utils.create_auth_flow_token(
            payload={
                "flow_type": FlowType.SIGNUP,
                "sub": data.email,
                "next_step": SignupStep.VERIFY_OTP,
            },
            domain=cookie_domain,
        )
    
    async def verify_signup_otp(
        self, 
        data: UserCreate,
        user_agent: str | None = None,
        ip_address: str | None = None,
        cookie_domain=None,
    ):
        if not self.cookies or not self.cookies.auth_flow:
            raise exceptions.SESSION_NOT_FOUND_EXCEPTION

        auth_flow: AuthFlowPayload = decode_auth_flow_jwt(self.cookies.auth_flow)
        if (
            auth_flow.flowType is not FlowType.SIGNUP
            or auth_flow.current_step is not SignupStep.VERIFY_OTP
        ):
            raise exceptions.INVALID_AUTH_STEP_EXCEPTION
        
        try:
            utils.verify_otp(of="signup", sub=data.email, code=data.otp_code)
        except Exception as e:
            raise BaseAppException(
                message="Invalid OTP, check again",
                errors=[
                    {
                        "field": "otp",
                        "message": f"{str(e)}",
                    }
                ],
            )
        
        dict_data = {
            **data.model_dump(exclude={"otp_code", "password"}),
            "hashed_password": utils.hash_password(data.password),
        }

        user_data = UserInCreate(**dict_data)

        user_service = UserService(
            db_session=self.session, 
            current_user=None,
            cookies=self.cookies,
        )
        user = await user_service.create_user(data=user_data)
        
                
        access_token = utils.create_access_token(
            subject=user.public_id,
            domain=cookie_domain,
        )
        refresh_token = self.create_refresh_token(
            user_public_id=user.public_id,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        ) #utils.create_refresh_token(subject=user.public_id)

        return (user, access_token, refresh_token)


    # def send_reset_password_otp(self):
    #     if not self.cookies or not self.cookies.auth_flow:
    #         raise exceptions.SESSION_NOT_FOUND_EXCEPTION

    #     auth_flow: AuthFlowPayload = decode_auth_flow_jwt(self.cookies.auth_flow)

    #     if auth_flow.flowType is not FlowType.RESET_PASSWORD:
    #         raise exceptions.INVALID_AUTH_STEP_EXCEPTION

    #     if auth_flow.step is ResetPasswordStep.NEW_PASSWORD:
    #         raise exceptions.STEP_ALREADY_PASSED_EXCEPTION
    #     if auth_flow.step is not ResetPasswordStep.OTP:
    #         raise exceptions.INVALID_AUTH_STEP_EXCEPTION

    #     contact = auth_flow.contact.contact

    #     statement = select(User).where(User.contact == contact)
    #     existing_user = self.session.exec(statement).first()
    #     if existing_user is None:
    #         raise ValueError("User not found.")

    #     statement = (
    #         select(ResetPasswordOtp)
    #         .where(ResetPasswordOtp.user_uuid == existing_user.public_id)
    #         .with_for_update()
    #     )

    #     existing_otp = self.session.exec(statement).first()

    #     if not existing_otp:
    #         raise ValueError("OTP not found. Expired session, please login")

    #     if not existing_otp.can_resend:
    #         raise ValueError(
    #             "You can only request new otp after 3 minutes, Please check your inbox again"
    #         )

    #     # I need to reset the resend_count, or just deleted the otp table after some time
    #     if existing_otp.resend_count >= 11:
    #         raise ValueError("Too many attempts, please try again letter")

    #     num_otp, hashed_otp = utils.generate_otp()

    #     existing_otp.hashed_otp = hashed_otp
    #     existing_otp.triggered_update()

    #     self.session.add(existing_otp)
    #     self.session.commit()
    #     self.session.refresh(existing_otp)

    #     # Send OTP to user's email or phone
    #     print(f"OTP sent to {contact}: {num_otp}")
    #     return existing_user

    # def verify_reset_password_otp(self, otp: OneTimePassword):
    #     if not self.cookies or not self.cookies.auth_flow:
    #         raise exceptions.SESSION_NOT_FOUND_EXCEPTION

    #     auth_flow: AuthFlowPayload = decode_auth_flow_jwt(self.cookies.auth_flow)

    #     if auth_flow.flowType is not FlowType.RESET_PASSWORD:
    #         raise exceptions.INVALID_AUTH_STEP_EXCEPTION

    #     if auth_flow.step is ResetPasswordStep.NEW_PASSWORD:
    #         raise exceptions.STEP_ALREADY_PASSED_EXCEPTION
    #     if auth_flow.step is not ResetPasswordStep.OTP:
    #         raise exceptions.INVALID_AUTH_STEP_EXCEPTION

    #     contact = auth_flow.contact.contact

    #     user_statement = select(User).where(User.contact == contact)  # of user
    #     user = self.session.exec(user_statement).first()

    #     if user is None:
    #         raise ValueError("User not found.")

    #     statement = select(ResetPasswordOtp).where(
    #         ResetPasswordOtp.user_uuid == user.public_id
    #     )
    #     existing_otp = self.session.exec(statement).first()

    #     if not existing_otp:
    #         raise ValueError("OTP not found.")

    #     if existing_otp.is_expired:
    #         raise BaseAppException(
    #             message="OTP codes expired",
    #             errors=[
    #                 {
    #                     "field": "otp",
    #                     "message": "OTP has expired",
    #                 }
    #             ],
    #         )

    #     if existing_otp.attempts > 3:
    #         raise BaseAppException(
    #             message="Maximum attempts reached. Please request a new OTP",
    #             errors=[
    #                 {
    #                     "field": "otp",
    #                     "message": "Maximum attempts reached. Please request a new OTP",
    #                 }
    #             ],
    #         )

    #     if not utils.verify_password(otp.otp_code, existing_otp.hashed_otp):
    #         existing_otp.attempts += 1
    #         self.session.commit()
    #         raise BaseAppException(
    #             message="Invalid OTP, check again",
    #             errors=[
    #                 {
    #                     "field": "otp",
    #                     "message": "Incorrect OTP codes",
    #                 }
    #             ],
    #         )
    #     # Mark user as verified if not verified account, and delete his otp table
    #     user.is_verified = True
    #     self.session.commit()
    #     self.session.refresh(user)

    #     # Delete the existing OTP now that it's verified
    #     self.session.delete(existing_otp)
    #     self.session.commit()  # commit deletion

    #     jwt_token = utils.create_auth_flow_token(
    #         payload={
    #             "flow_type": FlowType.RESET_PASSWORD,
    #             "contact": contact,
    #             "step": ResetPasswordStep.NEW_PASSWORD,
    #         },
    #     )

    #     return user, jwt_token

    # def reset_new_password(self, new_password: ChangedPasswords):
    #     if not self.cookies or not self.cookies.auth_flow:
    #         raise exceptions.SESSION_NOT_FOUND_EXCEPTION

    #     auth_flow: AuthFlowPayload = decode_auth_flow_jwt(self.cookies.auth_flow)

    #     if auth_flow.flowType is not FlowType.RESET_PASSWORD:
    #         raise exceptions.INVALID_AUTH_STEP_EXCEPTION

    #     if auth_flow.step is not ResetPasswordStep.NEW_PASSWORD:
    #         raise exceptions.STEP_ALREADY_PASSED_EXCEPTION

    #     contact = auth_flow.contact.contact

    #     user_statement = select(User).where(User.contact == contact)  # of user
    #     user = self.session.exec(user_statement).first()

    #     if user is None:
    #         raise ValueError("User not found.")

    #     if utils.verify_password(new_password.password, user.hashed_password):
    #         raise ValueError("You can't use your old password as new one")

    #     hashed_pswd = utils.hash_password(new_password.password)
    #     user.hashed_password = hashed_pswd

    #     self.session.add(user)
    #     self.session.commit()
    #     self.session.refresh(user)

    #     return user

    def create_refresh_token(
        self,
        user_public_id: uuid.UUID,
        user_agent: str | None = None,
        ip_address: str | None = None,
        cookie_domain=None,
    ) -> dict:

        token_dict: dict = utils.generate_refresh_token(domain=cookie_domain)
        expires_at = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

        refresh_token = RefreshToken(
            token=token_dict.get("value"),
            user_public_id=user_public_id,  # internal user.id
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        self.session.add(refresh_token)
        self.session.commit()
        self.session.refresh(refresh_token)

        return token_dict

    def refresh_access_token(self, cookie_domain=None):
        if not self.cookies or not self.cookies.refresh_token:
            raise exceptions.SESSION_NOT_FOUND_EXCEPTION

        cookie_token = self.cookies.refresh_token

        # 1. Look for the old token (allow rotated_to link)
        old_token = self.session.exec(
            select(RefreshToken)
            .where(
                (RefreshToken.token == cookie_token) | 
                (RefreshToken.rotated_to_token == cookie_token),
                RefreshToken.expires_at > datetime.utcnow()
            )#.with_for_update()  # prevent race condition
        ).first()

        if not old_token:
            raise exceptions.SESSION_NOT_FOUND_EXCEPTION

        # 2. If already rotated, return the new token (idempotent)
        if old_token.rotated_to_token:
            new_token = self.session.exec(
                select(RefreshToken).where(RefreshToken.token == old_token.rotated_to_token)
            ).first()
            new_refresh_token = utils.token_to_cookie(new_token.token, domain=cookie_domain)

            new_access_token = utils.create_access_token(subject=old_token.user_public_id, domain=cookie_domain)
            return new_access_token, new_refresh_token

        # 3. Create new refresh token
        refresh_token_dict = self.create_refresh_token(old_token.user_public_id, cookie_domain=cookie_domain)
        new_refresh_token = refresh_token_dict.get("value") 

        new_access_token = utils.create_access_token(subject=old_token.user_public_id, domain=cookie_domain)

        # 4. Rotate old token safely
        old_token.revoked = True
        old_token.rotated_to_token = new_refresh_token
        self.session.add(old_token)
        self.session.commit()

        return new_access_token, refresh_token_dict
    
    
    def revoke_refresh_token(self):
        if not self.cookies or not self.cookies.refresh_token:
            raise exceptions.SESSION_NOT_FOUND_EXCEPTION
        
        token = self.cookies.refresh_token

        # only this session/device is revoked, not others.
        self.session.exec(
            update(RefreshToken)
            .where(RefreshToken.token == token)
            .values(revoked=True)
        )
        self.session.commit()

