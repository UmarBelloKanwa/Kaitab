from fastapi import APIRouter, Depends, Response, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from typing import Annotated
from .service import UserService
from .schemas import UserInfo
from .dependencies import get_auth

user_router = APIRouter()

@cbv(user_router)
class UserController:
    service: UserService = Depends(get_auth)
    
    @user_router.get('/professions')
    def get_user_profession(self):
        try:
            return self.service.get_all_professions()
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @user_router.post('/set-info')
    def store_user_info(self, data: UserInfo):
        try:
            user, access_token = self.service.store_user_info(data)
            response = JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "User info is successfully stored",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type,
                        "is_verified": user.is_verified,
                        "is_profile_complete": user.is_profile_complete
                    }
                }
            )
            
            response.set_cookie(**access_token) # New Access Token with is profile completed "yet"
        
            return response

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
   