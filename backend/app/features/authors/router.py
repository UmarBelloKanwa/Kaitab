from fastapi import APIRouter, Depends, Form, UploadFile, File, HTTPException, status
from fastapi_utils.cbv import cbv
from .service import AuthorService
from .schemas import UpdateAuthorProfile
from .dependencies import get_db_session
from uuid import UUID
import json

author_router = APIRouter()


@cbv(author_router)
class AuthorController:
    service: AuthorService = Depends(get_db_session)

    # @author_router.get("/professions")
    # def get_user_profession(self):
    #     return self.service.get_all_professions()

    @author_router.get("/profile")
    async def get_user_profile(self):
        user = await self.service.get_author_profile()
        return {"user": user}

    @author_router.get("/profile/{author_public_id}")
    async def get_user_profile_by_id(self, author_public_id: UUID):
        user = await self.service.get_author_profile(author_public_id)
        return {"user": user}

    @author_router.post(
        "/follow/{author_public_id}", status_code=status.HTTP_201_CREATED
    )
    async def follow_author(self, author_public_id: UUID):
        new_follow = await self.service.follow_author(author_public_id)
        return new_follow

    @author_router.delete("/unfollow/{author_public_id}")
    async def unfollow_author(self, author_public_id: UUID):
        return await self.service.unfollow_author(author_public_id)

    @author_router.get("/followed-by/{user_public_id}")
    async def authors_followed_by_user(
        self,
        user_public_id: UUID,
        limit: int = 10,
        offset: int = 0,
    ):
        return await self.service.get_authors_followed_by_user(user_public_id, limit=limit, offset=offset)

    @author_router.get("/{author_id}/followers-count")
    async def author_followers_count(self, author_id: UUID):
        return await self.service.get_author_followers_count(author_id)

    @author_router.get("/authors-to-follow")
    async def all_authors_to_follow(self, limit: int = 10, offset: int = 0,):
        return await self.service.get_authors_to_follow(limit=limit, offset=offset)

    # Update author profile details
    @author_router.put("/update-profile")
    async def update_user_profile(
        self,
        profile_picture: UploadFile = File(None),
        cover_photo: UploadFile = File(None),
        short_bio: str = Form(None),
        location: str = Form(None),
        expertise_area: str = Form(None),
        about_self: str = Form(None),
        social_links: str = Form(None),
        interested_topic_ids: str = Form(None),
        # user_profession: str = Form(None),
    ):
        # Parse JSON strings manually before passing into the Pydantic model
        social_links_parsed = None
        if social_links:
            try:
                social_links_parsed = json.loads(social_links)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400, detail="Invalid JSON for social_links"
                )

        topic_ids_parsed = None
        if interested_topic_ids:
            try:
                topic_ids_parsed = json.loads(interested_topic_ids)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400, detail="Invalid JSON for interested_topic_ids"
                )

        # user_profession_parsed = None
        # if user_profession:
        #     try:
        #         user_profession_parsed = UserProfession(user_profession)
        #     except ValueError:
        #         raise HTTPException(
        #             status_code=400,
        #             detail=f"user_profession must be one of {[e.value for e in UserProfession]}",
        #         )

        data = UpdateAuthorProfile(
            profile_picture_name=profile_picture.filename if profile_picture else None,
            cover_photo_name=cover_photo.filename if cover_photo else None,
            short_bio=short_bio,
            location=location,
            expertise_area=expertise_area,
            about_self=about_self,
            social_links=social_links_parsed,
            interested_topic_ids=topic_ids_parsed,
            # user_profession=user_profession_parsed,
        )

        user = await self.service.update_author_profile(
            data=data, profile_picture=profile_picture, cover_photo=cover_photo
        )
        return {"message": "User profile updated successfully", "user": user}
