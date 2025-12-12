from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .service import FeedService
from .dependencies import get_db_session

feed_router = APIRouter()


@cbv(feed_router)
class FeedController:
    service: FeedService = Depends(get_db_session)

    @feed_router.get("/authors/posts")
    async def get_all_authors_posts(self, limit: int = 10, offset: int = 0):
        return await self.service.get_all_authors_posts(limit, offset)

    @feed_router.get("/search")
    async def search_books(self, query: str, limit: int = 10, offset: int = 0):
        return await self.service.search_books(query, limit, offset)
    
    # ARTICLES
    @feed_router.get("/articles")
    def get_articles_list(self, limit: int = 10, offset: int = 0):
        return self.service.get_feed_articles_with_author(limit=limit, offset=offset)
    
  
