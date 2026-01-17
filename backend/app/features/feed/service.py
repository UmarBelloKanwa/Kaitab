from sqlmodel import Session, select, col, or_, desc, func, literal, case, exists
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from ..posts.models import AuthorPost, AuthorPostLike, AuthorPostComment
from ..books.models import Book, BookChapter
from ..articles.models import Article
from ..subscriptions.service import SubscriptionService
from typing import List


class FeedService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    async def search_books(self, query: str, limit: int = 10, offset: int = 0):
        # Books
        book_statement = ( 
            select(Book)
            .where(
                or_(
                    col(Book.name).ilike(f"%{query}%"),
                    col(Book.description).ilike(f"%{query}%"),
                    col(Book.author).ilike(f"%{query}%"),
                )
            )
            .offset(offset)
            .limit(limit)
        )
        books = self.session.exec(book_statement).all()

        # Posts
        post_statement = (
            select(AuthorPost)
            .where(col(AuthorPost.content).ilike(f"%{query}%"))
            .offset(offset)
            .limit(limit)
        )
        posts = self.session.exec(post_statement).all()

        # Chapters
        chapter_statement = (
            select(BookChapter)
            .where(col(BookChapter.title).ilike(f"%{query}%"))
            .offset(offset)
            .limit(limit)
        )
        chapters = self.session.exec(chapter_statement).all()

        return {
            "books": books,
            "posts": posts,
            "chapters": chapters,
            "total_count": len(books) + len(posts) + len(chapters),
        }

    async def get_all_authors_posts(self, limit: int = 10, offset: int = 0):
        user_public_id = getattr(self.current_user, "sub", None)

        # Like counts subquery
        like_counts_subq = (
            select(
                AuthorPostLike.post_public_id,
                func.coalesce(func.count(AuthorPostLike.id), 0).label("like_count")
            )
            .group_by(AuthorPostLike.post_public_id)
            .subquery()
        )

        # Comment counts subquery
        comment_counts_subq = (
            select(
                AuthorPostComment.post_public_id,
                func.coalesce(func.count(AuthorPostComment.id), 0).label("comment_count")
            )
            .group_by(AuthorPostComment.post_public_id)
            .subquery()
        )

        # Correct way: Use `case(exists(), ...)` 
        liked_by_user_expr = (
            case(
                (
                    exists().where(
                        (AuthorPostLike.post_public_id == AuthorPost.public_id)
                        & (AuthorPostLike.user_public_id == user_public_id)
                    ),
                    literal(True),
                ),
                else_=literal(False),
            )
            if user_public_id
            else literal(False)
        )

        # Main query
        statement = (
            select(
                AuthorPost,
                func.coalesce(like_counts_subq.c.like_count, 0).label("like_count"),
                func.coalesce(comment_counts_subq.c.comment_count, 0).label("comment_count"),
                liked_by_user_expr.label("liked_by_user"),
            )
            .options(
                selectinload(AuthorPost.book),
                selectinload(AuthorPost.author),
            )
            .outerjoin(like_counts_subq, like_counts_subq.c.post_public_id == AuthorPost.public_id)
            .outerjoin(comment_counts_subq, comment_counts_subq.c.post_public_id == AuthorPost.public_id)
            .order_by(desc(AuthorPost.created_at))
            .limit(limit)
            .offset(offset)
        )

        result = self.session.execute(statement)
        rows = result.all()

        posts_data = []
        for post, like_count, comment_count, liked_by_user in rows:
            author= post.author.model_dump(exclude={"id"})
            data = post.model_dump(exclude={"id", "comments", "likes", "book_id"})
            book_dict = post.book.model_dump() if post.book else None
            if book_dict:
                book_dict["topics"] = [topic.name for topic in post.book.topics]
                book_dict["custom_topics"] = [topic["name"] for topic in post.book.custom_topics]
            data.update({
                "book": book_dict,
                "author": author,
                "like_count": like_count,
                "comment_count": comment_count,
                "liked_by_user": bool(liked_by_user),  # Now correct: True/False
            })

            posts_data.append(data)

        return posts_data
    
    def get_feed_articles_with_author(
        self,
        limit: int = 10,
        offset: int = 0
    ) -> List[dict]:

        # Select full Article model (needed for selectinload)
        statement = (
            select(Article)
            .options(selectinload(Article.author))  # eager load author
            .order_by(Article.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        # Execute query
        result = self.session.exec(statement).all()

        subscription_service = SubscriptionService(
            cookies=self.cookies,
            current_user=self.current_user,
            db_session=self.session,
        )

        articles = []
        for row in result:
            is_free = row.is_free
            has_access = is_free

            if not is_free and self.current_user:
                has_access = subscription_service.is_subscribed(
                    author_public_id=row.author_public_id
                )

            articles.append(
                {
                        "author": row.author.model_dump(exclude=["id"]) if row.author else None,
                        "public_id": row.public_id,
                        "title": row.title,
                        "subtitle": row.subtitle,
                        "preview_text": row.preview_text,
                        "cover_photo_url": row.cover_photo_url,
                        "created_at": row.created_at,
                        "author_public_id": row.author_public_id,
                        
                        "is_free": is_free,
                        "is_locked": not has_access,
                }
            )


        return articles