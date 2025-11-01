from sqlmodel import Session, select, col, or_, desc, func, literal
from app.features.auth.schemas import CurrentUser, UserCookies
from ..posts.models import BookPost, BookPostLike, BookPostComment
from ..books.models import Book, BookChapter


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
            select(BookPost)
            .where(col(BookPost.content).ilike(f"%{query}%"))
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

    async def get_all_books_posts(self, limit: int = 10, offset: int = 0):
        user_public_id = getattr(self.current_user, "sub", None)

        # Subquery to count likes per post
        like_counts_subq = (
            select(
                BookPostLike.post_public_id,
                func.count(BookPostLike.id).label("like_count"),
            )
            .group_by(BookPostLike.post_public_id)
            .subquery()
        )

        # Subquery to count comments per post
        comment_counts_subq = (
            select(
                BookPostComment.post_public_id,
                func.count(BookPostComment.id).label("comment_count"),
            )
            .group_by(BookPostComment.post_public_id)
            .subquery()
        )

        # Base statement: fetch posts
        statement = (
            select(
                BookPost,
                like_counts_subq.c.like_count,
                comment_counts_subq.c.comment_count,
            )
            .outerjoin(
                like_counts_subq,
                BookPost.public_id == like_counts_subq.c.post_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                BookPost.public_id == comment_counts_subq.c.post_public_id,
            )
            .order_by(desc(BookPost.created_at))
            .offset(offset)
            .limit(limit)
        )

        # Add liked_by_user when logged in
        if user_public_id:
            user_likes_subq = (
                select(BookPostLike.post_public_id)
                .where(BookPostLike.user_public_id == user_public_id)
                .subquery()
            )

            statement = statement.add_columns(
                BookPost.public_id.in_(select(user_likes_subq.c.post_public_id)).label("liked_by_user")
            )
        else:
            statement = statement.add_columns(literal(False).label("liked_by_user"))

        # Execute query
        results = self.session.exec(statement).all()

        posts_data = []
        for post, like_count, comment_count, liked_by_user in results:
            data = post.model_dump(exclude=["id", "comments", "likes"])
            data["like_count"] = like_count or 0
            data["comment_count"] = comment_count or 0
            data["liked_by_user"] = bool(liked_by_user)
            posts_data.append(data)

        return posts_data
