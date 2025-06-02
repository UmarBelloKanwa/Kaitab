from fastapi import APIRouter, Depends, Response, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import UserCreate, UserRequestOtp, OneTimePassword, UserRequestLogin, UserContact, AuthFlowRequest, ChangedPasswords
from .dependencies import get_auth
from .service import AuthService

auth_router = APIRouter() # Thunder client

@cbv(auth_router)
class AuthController:
    service: AuthService = Depends(get_auth) 
    
    @auth_router.post("/auth-flow")
    def get_contact_and_set_auth_flow(self, response: Response, data: AuthFlowRequest):
        try:
            jwt_token = self.service.generate_auth_flow_jwt(data)
            response.set_cookie(
                key="auth_flow",
                httponly=True,
                value=jwt_token,        
                secure=IS_PRODUCTION,  # Set to False for local development
                domain="localhost",
                samesite="strict",
                path="/"
            )
            
            return response
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
    
    @auth_router.post("/register")
    @auth_router.post("/create-account")
    @auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
    def signup(self, request: Request, data: UserCreate):
        try:
            token = request.cookies.get("auth-flow")
            

            user = self.service.signup_user(data)
            return JSONResponse(
                status_code=status.HTTP_201_CREATED,
                content={
                    "message": "User created successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type,
                        "is_verified": user.is_verified,
                        "is_profile_complete": user.is_profile_complete
                    }
                }
            )

        except ValueError as e: 
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
    @auth_router.post("/signup/send-otp", status_code=status.HTTP_200_OK)
    def send_signup_otp(self, response: Response, data: UserRequestOtp):
        try:
            user = self.service.send_signup_otp(data)
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "OTP sent successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type,
                        "is_verified": user.is_verified,
                        "is_profile_complete": user.is_profile_complete
                    }
                }
            )

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise e
    
    @auth_router.post("/signup/verify-otp", status_code=status.HTTP_200_OK)
    def verify_signup_otp(self, response: Response, otp: OneTimePassword):
        try:
            user = self.service.verify_signup_otp(otp)
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "OTP verified successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type,
                        "is_verified": user.is_verified,
                        "is_profile_complete": user.is_profile_complete
                    }
                }
            )

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @auth_router.post('/login')
    @auth_router.post('/token')
    def user_login(self, response: Response, data: UserRequestLogin):
        try :
            user, token_dict = self.service.get_user_access_token(data)
            
            if not user.is_verified or not user.is_profile_complete:
                return JSONResponse(
                    status_code=status.HTTP_200_OK,
                    content={
                        "user": {
                            "public_id": str(user.public_id),
                            "contact": user.contact,
                            "contact_type": user.contact_type,
                            "is_verified": user.is_verified,
                            "is_profile_complete": user.is_profile_complete
                        }
                    }
                )
            
            if type(token_dict) is dict and token_dict['value'] is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, 
                    detail=f"Incorrect {user.contact_type}  or password",
                )
            
            response = JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status": "success",
                    "message": "User logged in successfully!"
                }
            )

            response.set_cookie(**token_dict)
            
            return response
            
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
        
    @auth_router.post('/forgot-password')
    def forgot_password_request(self, user_contact: UserContact):
        try:
            user = self.service.forgot_password_request(user_contact)
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "OTP codes sent successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type
                    }
                }
            )

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @auth_router.post('/forgot-password/send-otp', status_code=status.HTTP_200_OK)
    def send_forgot_password_otp(self, user_contact: UserContact):
        try:
            user = self.service.send_forgot_password_otp(user_contact)
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "OTP codes sent successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type
                    }
                }
            )

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
        
    @auth_router.post("/forgot-password/verify-otp", status_code=status.HTTP_200_OK)
    def verify_forgot_password_otp(self, response: Response, otp: OneTimePassword):
        try:
            user, token_dict = self.service.verify_forgot_password_otp(otp)
            
            response = JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status": "success",
                    "message": "User is verified"
                }
            )

            # We will use the token to allow him to change password
            response.set_cookie(**token_dict)
            
            return response

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @auth_router.post("/forgot-password/change-password")
    def change_user_password(self, request: Request, new_password: ChangedPasswords):
        try:
            reset_pswd_token = request.cookies.get("reset_pswd_token")
            
            if reset_pswd_token is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid request")
            
            user = self.service.reset_new_password(reset_pswd_token, new_password)
            if user is None:
                raise ValueError('An unexped error occured, user is not found')   

            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "Password changed successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                    }
                }
            )

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))