from fastapi import APIRouter, Depends, Response, status, BackgroundTasks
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


auth_router = APIRouter()

@cbv(auth_router)
class AuthController:
    service: AuthService = Depends(get_db_session)

    @auth_router.post("/login/email")
    async def login_by_email(self, email: UserEmail, background_tasks: BackgroundTasks):
        auth_flow = await self.service.login_by_email(email=email.email, background_tasks=background_tasks)
        response = JSONResponse(
            status_code=200, content={"message": "Contact received successfully."}
        )
        response.set_cookie(**auth_flow)
        return response

    @auth_router.post("/login/verify-otp")
    def verify_login_otp(self, data: OneTimePassword):
        user, access_token, refresh_token = self.service.verify_login_otp(data)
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

        response.delete_cookie(key="auth_flow")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response
    
    @auth_router.post("/login")
    def login(self, data: LoginUser):
        user, access_token, refresh_token = self.service.login(data)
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

        response.delete_cookie(key="auth_flow")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response

    @auth_router.post("/signup")
    async def signup(self, data: PreUserCreate, background_tasks: BackgroundTasks):
        auth_flow = await self.service.signup(data=data, background_tasks=background_tasks)
        response = JSONResponse(
            status_code=200, content={"message": "Data received successfully."}
        )
        response.set_cookie(**auth_flow)
        return response

    @auth_router.post("/signup/verify-otp")
    async def verify_signup_otp(self, data: UserCreate):
        user, access_token, refresh_token = await self.service.verify_signup_otp(data)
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

        response.delete_cookie(key="auth_flow")
        response.set_cookie(
            **access_token
        )  # Acces Token this should be your HttpOnly JWT cookie
        response.set_cookie(**refresh_token)  # Refresh token for access token

        return response
        

    # @auth_router.post("/signup/contact")
    # def get_signup_contact(self, contact: UserContact):
    #     jwt_dict = self.service.get_signup_contact(contact)
    #     response = JSONResponse(
    #         status_code=200, content={"message": "Contact received successfully."}
    #     )
    #     response.set_cookie(**jwt_dict)
    #     return response

    # @auth_router.post("/register")
    # @auth_router.post("/create-account")
    # @auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
    # def signup(self, data: UserPassword):
    #     user, jwt_dict = self.service.signup_user(data)
    #     response = JSONResponse(
    #         status_code=status.HTTP_201_CREATED,
    #         content={
    #             "message": "User created successfully",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #                 "is_verified": user.is_verified,
    #                 "is_profile_complete": user.is_profile_complete,
    #             },
    #         },
    #     )

    #     response.set_cookie(**jwt_dict)

    #     return response

    # @auth_router.post("/signup/send-otp", status_code=status.HTTP_200_OK)
    # def send_signup_otp(self):
    #     user = self.service.send_signup_otp()
    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "OTP sent successfully",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #                 "is_verified": user.is_verified,
    #                 "is_profile_complete": user.is_profile_complete,
    #             },
    #         },
    #     )
    #     return response

    # @auth_router.post("/signup/verify-otp", status_code=status.HTTP_200_OK)
    # def verify_signup_otp(self, otp: OneTimePassword):
    #     user, access_token, refresh_token = self.service.verify_signup_otp(otp)
    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "OTP verified successfully",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #                 "is_verified": user.is_verified,
    #                 "is_profile_complete": user.is_profile_complete,
    #             },
    #         },
    #     )

    #     response.delete_cookie(key="auth_flow")
    #     response.set_cookie(
    #         **access_token
    #     )  # Acces Token this should be your HttpOnly JWT cookie
    #     response.set_cookie(**refresh_token)  # Refresh token for access token

    #     return response

    # @auth_router.post("/login/contact")
    # def get_login_contact(self, response: Response, contact: UserContact):
    #     jwt_dict = self.service.get_login_contact(contact)
    #     response = JSONResponse(
    #         status_code=200, content={"message": "Contact received successfully."}
    #     )
    #     response.set_cookie(**jwt_dict)
    #     return response

    # @auth_router.post("/login")
    # @auth_router.post("/token")
    # def user_login(self, response: Response, data: UserRequestLogin):
    #     user, token_dict, refresh_token = self.service.get_user_access_token(data)

    #     response = JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "message": "User logged in successfully!",
    #             "user": {
    #                 "public_id": str(user.public_id),
    #                 "contact": user.contact,
    #                 "contact_type": user.contact_type,
    #                 "is_verified": user.is_verified,
    #                 "is_profile_complete": user.is_profile_complete,
    #             },
    #         },
    #     )

    #     response.set_cookie(
    #         **token_dict
    #     )  # May be access_token if is already verified, if not auth_flow cookie

    #     if refresh_token:
    #         response.set_cookie(**refresh_token)
    #         response.delete_cookie(key="auth_flow")  # Remove auth flow cookie if exists

    #     return response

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
    def refresh_token(self):
        new_access_token = self.service.refresh_token()

        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Access token refreshed"},
        )
        response.set_cookie(**new_access_token)  # sends new cookie
        return response
