from fastapi import APIRouter, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .service import ArticleService
from ..posts.schemas import CommentCreate
from .dependencies import get_db_session
from typing import List
from app.core.auth import get_user
from uuid import UUID
from typing import Optional
import json


article_router = APIRouter()


@cbv(article_router)
class ArticleController:
    service: ArticleService = Depends(get_db_session)

    @article_router.post("/publish")
    async def publish_article(
        self, 
        is_free: bool = Form(..., alias="isFree"),
        title: str = Form(...),
        subtitle: Optional[str] = Form(None),
        content: str = Form(...), 
        files: List[UploadFile] = File([]), 
        temp_urls: List[str] = Form([], alias="tempUrls"), 
        user= Depends(get_user)
    ):
        try:
            content_dict = json.loads(content)  # <-- use json.loads, not json.load
        except Exception as e:
            raise ValueError(f"Invalid content data: {e}")
        
        if len(files) != len(temp_urls):
            raise ValueError("Number of files does not match number of temp URLs")

        article = await self.service.publish_article(
            is_free=is_free,
            title=title,
            subtitle=subtitle,
            content=content_dict,
            files=files,
            temp_urls=temp_urls
        )
        
        return article
    
    @article_router.get("/{author_handle}/articles/{article_id}")
    async def get_author_article(self, author_handle: str, article_id: UUID):
        return await self.service.get_author_article(author_handle=author_handle, article_public_id=article_id)
    
    # get all comments
    @article_router.get("/{article_id}/comments")
    def list_article_comments(self, article_id: UUID):
        return self.service.get_article_comments(article_public_id=article_id)
    
    # make like
    @article_router.post("/{article_id}/like")
    def like_on_article(self, article_id: UUID, user= Depends(get_user)):
        return self.service.make_like_to_article(article_public_id=article_id)
        
    # remove like
    @article_router.delete("/{article_id}/unlike")
    def delete_like_to_article(self, article_id: UUID, user= Depends(get_user)):
        return self.service.remove_like_on_article(article_public_id=article_id)

    # make comment
    @article_router.post("/{article_id}/comment")
    async def post_comment_to_article(self, article_id: UUID, comment: CommentCreate, user= Depends(get_user)):
        return await self.service.post_article_comment(article_public_id=article_id, comment=comment)

    # remove comment
    @article_router.delete("/{comment_id}/comment")
    async def remove_comment_to_article(self, comment_id: int, user= Depends(get_user)):
        return await self.service.remove_article_comment(comment_public_id=comment_id)

    # get feed articles
    @article_router.get("/articles")
    def get_all_articles(self):
        pass
    
    
    
    
