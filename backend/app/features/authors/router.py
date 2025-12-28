from fastapi import APIRouter, Depends, Form, UploadFile, File, HTTPException, status
from fastapi_utils.cbv import cbv
from .service import AuthorService
from .schemas import UpdateAuthorProfile, AuthorProfileResponse
from .dependencies import get_db_session
from app.core.auth import get_user
from uuid import UUID
import json

author_router = APIRouter()


@cbv(author_router)
class AuthorController:
    service: AuthorService = Depends(get_db_session)
    
    @author_router.get("/{author_handle}/profile")
    def get_author_profile(self, author_handle: str):
        author = self.service.get_author(author_handle=author_handle)
        return author

    @author_router.post(
        "/follow/{author_public_id}", status_code=status.HTTP_201_CREATED
    )
    async def follow_author(self, author_public_id: UUID, user=Depends(get_user)):
        new_follow = await self.service.follow_author(author_public_id)
        return new_follow

    @author_router.delete("/unfollow/{author_public_id}")
    async def unfollow_author(self, author_public_id: UUID, user=Depends(get_user)):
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

    @author_router.get("/authors/to-follow")
    async def all_authors_to_follow(self, limit: int = 10, offset: int = 0,):
        return await self.service.get_authors_to_follow(limit=limit, offset=offset)
    
    @author_router.get("/all")
    async def all_authors(self, limit: int = 10, offset: int = 0,):
        return await self.service.get_all_authors(limit=limit, offset=offset)

    # Update author profile details
    @author_router.put("/update/profile")
    async def update_user_profile(
        self,
        name: str = Form(None),
        handle: str = Form(None),
        birth_date: str = Form(None),
        
        profile_picture: UploadFile = File(None),
        cover_photo: UploadFile = File(None),
        short_bio: str = Form(None),
        location: str = Form(None),
        expertise_area: str = Form(None),
        about_self: str = Form(None),
        social_links: str = Form(None),
        
        user=Depends(get_user)
        # interested_topic_ids: str = Form(None),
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

        # topic_ids_parsed = None
        # if interested_topic_ids:
        #     try:
        #         topic_ids_parsed = json.loads(interested_topic_ids)
        #     except json.JSONDecodeError:
        #         raise HTTPException(
        #             status_code=400, detail="Invalid JSON for interested_topic_ids"
        #         )

        data = UpdateAuthorProfile(
            name=name,
            handle=handle,
            birth_date = birth_date,

            profile_picture_name=profile_picture.filename if profile_picture else None,
            cover_photo_name=cover_photo.filename if cover_photo else None,
            short_bio=short_bio,
            location=location,
            expertise_area=expertise_area,
            about_self=about_self,
            social_links=social_links_parsed,
            # interested_topic_ids=topic_ids_parsed,
        )

        user = await self.service.update_author_profile(
            data=data, profile_picture=profile_picture, cover_photo=cover_photo
        )
        return {"message": "User profile updated successfully", "user": user}

    @author_router.get("/{author_handle}/books")
    async def get_author_books(self, author_handle: str, limit: int = 10, offset: int = 0):
        return await self.service.get_author_books(author_handle=author_handle, limit=limit, offset=offset)
    
    @author_router.get("/{author_handle}/book/{book_slug}")
    async def get_author_book_details(self, author_handle: str, book_slug: str):
        return await self.service.get_book_by_author_and_slug(author_handle=author_handle, book_slug=book_slug)
    
    @author_router.get("/{author_handle}/book/{book_slug}/comments")
    async def get_author_book_comments(self, author_handle: str, book_slug: str):
        return await self.service.get_book_comments_by_author_and_slug(author_handle=author_handle, book_slug=book_slug)
    
    @author_router.get("/me", response_model=AuthorProfileResponse)
    async def get_current_author(self, user=Depends(get_user)):
        author = await self.service.get_current_author()
        return author
    
    # ARTICLES
    @author_router.get("/{author_handle}/articles")
    def get_author_articles_list(self, author_handle: str, limit: int = 10, offset: int = 0):
        return self.service.get_author_articles_list(author_handle=author_handle, limit=limit, offset=offset)
    
  