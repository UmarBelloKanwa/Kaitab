from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .service import FeedService
from .dependencies import get_db_session

feed_router = APIRouter()


@cbv(feed_router)
class FeedController:
    service: FeedService = Depends(get_db_session)

    @feed_router.get("/books-posts")
    async def get_all_books_posts(self, limit: int = 10, offset: int = 0):
        return await self.service.get_all_books_posts(limit, offset)

    @feed_router.get("/search")
    async def search_books(self, query: str, limit: int = 10, offset: int = 0):
        return await self.service.search_books(query, limit, offset)
