from sqlmodel import Session, select, col, or_, desc, func, literal
from sqlalchemy.orm import selectinload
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

        # Subquery: Like counts
        like_counts_subq = (
            select(
                BookPostLike.post_public_id,
                func.coalesce(func.count(BookPostLike.id), 0).label("like_count")
            )
            .group_by(BookPostLike.post_public_id)
            .subquery()
        )

        # Subquery: Comment counts
        comment_counts_subq = (
            select(
                BookPostComment.post_public_id,
                func.coalesce(func.count(BookPostComment.id), 0).label("comment_count")
            )
            .group_by(BookPostComment.post_public_id)
            .subquery()
        )

        # Subquery: Whether current user liked the post (scalar subquery)
        liked_by_user_subq = (
            select(1)
            .where(
                (BookPostLike.post_public_id == BookPost.public_id) &
                (BookPostLike.user_public_id == user_public_id)
            )
            .limit(1)
            .exists()
            .select()
        ) if user_public_id else literal(False).select()

        # Main query
        statement = (
            select(
                BookPost,
                func.coalesce(like_counts_subq.c.like_count, 0).label("like_count"),
                func.coalesce(comment_counts_subq.c.comment_count, 0).label("comment_count"),
                (liked_by_user_subq if user_public_id else literal(False)).label("liked_by_user")
            )
            .options(
                selectinload(BookPost.book).selectinload(Book.author)
            )
            .outerjoin(like_counts_subq, like_counts_subq.c.post_public_id == BookPost.public_id)
            .outerjoin(comment_counts_subq, comment_counts_subq.c.post_public_id == BookPost.public_id)
            .order_by(desc(BookPost.created_at))
            .limit(limit)
            .offset(offset)
        )

        result = self.session.execute(statement)
        rows = result.all()  # Still in-memory, but minimal columns

        posts_data = []
        for post, like_count, comment_count, liked_by_user in rows:
            data = post.model_dump(exclude={"id", "comments", "likes", "book_id"})  # exclude FKs
            data.update({
                "like_count": like_count,
                "comment_count": comment_count,
                "liked_by_user": bool(liked_by_user),
            })

            if post.book:
                book_data = post.book.model_dump(exclude={"id", "author_id"})
                if post.book.author:
                    book_data["author"] = post.book.author.model_dump(exclude={"id"})
                else:
                    book_data["author"] = None
                data["book"] = book_data
            else:
                data["book"] = None

            posts_data.append(data)

        return posts_data