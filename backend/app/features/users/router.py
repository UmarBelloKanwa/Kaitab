from fastapi import (
    APIRouter,
    Depends,
    status
)
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .service import UserService
from .schemas import UserProfileResponse
from .dependencies import get_db_session
from uuid import UUID
from app.core.auth import get_user

user_router = APIRouter()

# User is follower, authors are followed

@cbv(user_router)
class UserController:
    service: UserService = Depends(get_db_session)

    @user_router.get("/profile")
    async def get_user_profile(self):
        user = await self.service.get_user_profile()
        return {"user": user}

    @user_router.get("/profile/{user_public_id}")
    async def get_user_profile_by_id(self, user_public_id: UUID):
        user = await self.service.get_user_profile(user_public_id=user_public_id)
        return {"user": user}

    @user_router.get("/me", response_model=UserProfileResponse)
    async def get_current_user(self, user=Depends(get_user)):
        return await self.service.get_user_profile()