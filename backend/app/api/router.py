from fastapi import APIRouter

from app.features.auth.router import auth_router
from app.features.users.router import user_router
# from app.features.books.router import book_router
from app.features.notifications.router import notification_router
from app.features.topics.router import topic_router
from app.features.feed.router import feed_router
from app.features.posts.router import post_router
from app.features.authors.router import author_router
from app.features.cortex.router import cortex_router
from app.features.articles.router import article_router
from app.features.feedback.router import feedback_router
from app.features.subscriptions.router import subscription_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(user_router, prefix="/user", tags=["user", "profiles"])
api_router.include_router(topic_router, prefix="/topic", tags=["topic", "interest"])
# api_router.include_router(book_router, prefix="/book", tags=["book", "pages"])
api_router.include_router(article_router, prefix="/article", tags=["article", "collection", "content"])
api_router.include_router(notification_router, prefix="/notification", tags=["notifications"])
api_router.include_router(feed_router, prefix="/feed", tags=["feed"])
api_router.include_router(post_router, prefix="/post", tags=["posts"])
api_router.include_router(author_router, prefix="/author", tags=["authors"])
api_router.include_router(cortex_router, prefix="/cortex", tags=["cortex"])
api_router.include_router(feedback_router, prefix="/feedback", tags=["feedback"])
api_router.include_router(subscription_router, prefix="/subs", tags=["subscription", "subs"])