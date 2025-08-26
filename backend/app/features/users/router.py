from fastapi import APIRouter, Depends, Response, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from typing import Annotated
from .service import UserService
from .schemas import UserInfo
from .dependencies import get_db_session

user_router = APIRouter()


@cbv(user_router)
class UserController:
    service: UserService = Depends(get_db_session)

    @user_router.get("/professions")
    def get_user_profession(self):
        return self.service.get_all_professions()

    @user_router.post("/set-info")
    async def store_user_info(self, data: UserInfo):
        user, access_token = await self.service.store_user_info(data)
        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "User info is successfully stored",
                "user": {
                    "public_id": str(user.public_id),
                    "contact": user.contact,
                    "contact_type": user.contact_type,
                    "is_verified": user.is_verified,
                    "is_profile_complete": user.is_profile_complete,
                },
            },
        )

        response.set_cookie(
            **access_token
        )  # New Access Token with is profile completed "yet"

        return response
