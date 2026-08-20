from fastapi import APIRouter, Depends, Response, status, BackgroundTasks, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import (
    UserPassword,
    OneTimePassword,
    UserRequestLogin,
    UserContact,
    ChangedPasswords,
    UserEmail,
    LoginUser,
    UserCreate,
    PreUserCreate
)
from .dependencies import get_db_session
from .service import AuthService
from app.core.auth import get_user
from .utils import COOKIE_DOMAIN, get_cookie_domain

auth_router = APIRouter()

@cbv(auth_router)
class AuthController:
    service: AuthService = Depends(get_db_session)

    @auth_router.post("/login/email")
    async def login_by_email(self, email: UserEmail, background_tasks: BackgroundTasks, request: Request):
        cookie_domain = get_cookie_domain(request)
        auth_flow = await self.service.login_by_email(email=email.email, background_tasks=background_tasks, cookie_domain=cookie_domain)
        response = JSONResponse(
            status_code=200, content={"message": "Contact received successfully."}
        )
        response.set_cookie(**auth_flow)
        return response

    @auth_router.post("/login/verify-otp")
    def verify_login_otp(self, data: OneTimePassword, request: Request):
        user_agent = request.headers.get("User-Agent")
        ip_address = request.client.host  # IP address
        cookie_domain = get_cookie_domain(request)
        
        user, access_token, refresh_token = self.service.verify_login_otp(
            otp=data,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        )
        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "OTP verified successfully",
                "user": {
                    "public_id": str(user.public_id),
                    "contact": user.contact,
                    "full_name": user.full_name,
                    "contact_type": user.contact_type,
                },
            },
        )

        response.delete_cookie(key="auth_flow", domain=cookie_domain, path="/")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response
    
    @auth_router.post("/login",)
    def login(self, data: LoginUser, request: Request):
        user_agent = request.headers.get("User-Agent")
        ip_address = request.client.host  # IP address
        cookie_domain = get_cookie_domain(request)
        
        user, access_token, refresh_token = self.service.login(
            credls=data,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        )
        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "OTP verified successfully",
                "user": {
                    "public_id": str(user.public_id),
                    "contact": user.contact,
                    "full_name": user.full_name,
                    "contact_type": user.contact_type,
                },
            },
        )

        response.delete_cookie(key="auth_flow", domain=cookie_domain, path="/")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response

    @auth_router.post("/signup")
    async def signup(self, data: PreUserCreate, background_tasks: BackgroundTasks, request: Request):
        cookie_domain = get_cookie_domain(request)
        auth_flow = await self.service.signup(data=data, background_tasks=background_tasks, cookie_domain=cookie_domain)
        response = JSONResponse(
            status_code=200, content={"message": "Data received successfully."}
        )
        response.set_cookie(**auth_flow)
        return response

    @auth_router.post("/signup/verify-otp")
    async def verify_signup_otp(self, data: UserCreate, request: Request):
        user_agent = request.headers.get("User-Agent")
        ip_address = request.client.host  # IP address
        cookie_domain = get_cookie_domain(request)
        
        user, access_token, refresh_token = await self.service.verify_signup_otp(
            data=data,
            user_agent=user_agent,
            ip_address=ip_address,
            cookie_domain=cookie_domain,
        )
        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "OTP verified successfully",
                "user": {
                    "public_id": str(user.public_id),
                    "contact": user.contact,
                    "full_name": user.full_name,
                    "contact_type": user.contact_type,
                },
            },
        )

        response.delete_cookie(key="auth_flow", domain=cookie_domain, path="/")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response


    # @auth_router.post("/reset-password/contact")
    # def request_reset_password(self):
    #     user, jwt = self.service.request_reset_password()
    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "OTP codes sent successfully",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #             },
    #         },
    #     )
    #     response.set_cookie(**jwt)
    #     return response

    # @auth_router.post("/reset-password/send-otp", status_code=status.HTTP_200_OK)
    # def send_reset_password_otp(self):
    #     user = self.service.send_reset_password_otp()
    #     return JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "OTP codes sent successfully",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #             },
    #         },
    #     )

    # @auth_router.post("/reset-password/verify-otp", status_code=status.HTTP_200_OK)
    # def verify_reset_password_otp(self, otp: OneTimePassword):
    #     user, token_dict = self.service.verify_reset_password_otp(otp)

    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={"status": "success", "message": "User is verified"},
    #     )

    #     # We will use the token to allow him to change password
    #     response.set_cookie(**token_dict)

    #     return response

    # @auth_router.post("/reset-password/set-new-password")
    # def change_user_password(self, data: ChangedPasswords):
    #     user = self.service.reset_new_password(data)

    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "User password changed successfully!",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #                 "is_verified": user.is_verified,
    #                 "is_profile_complete": user.is_profile_complete,
    #             },
    #         },
    #     )

    #     response.delete_cookie(key="auth_flow")  # Remove auth flow cookie if exists

    #     return response

    @auth_router.post("/refresh")
    def refresh_token(self, request: Request):
        cookie_domain = get_cookie_domain(request)
        new_access_token, new_refresh_token = self.service.refresh_access_token(cookie_domain=cookie_domain)

        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Access token refreshed"},
        )
        response.set_cookie(**new_refresh_token)  
        response.set_cookie(**new_access_token) # sends new cookie

        return response
    
    @auth_router.post("/logout")
    def logout(self, response: Response, request: Request, user= Depends(get_user)):
        self.service.revoke_refresh_token()
        cookie_domain = get_cookie_domain(request)

        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"detail": "Logged out successfully"}
        )

        response.delete_cookie(
            key="access_token", 
            domain=cookie_domain,
            path="/"
        )
        response.delete_cookie(
            key="refresh_token",
            domain=cookie_domain,
            path="/"
        )

        return response

