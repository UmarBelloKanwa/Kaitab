from sqlmodel import Session, select, col, or_, desc
from app.features.auth.schemas import CurrentUser, UserCookies
from app.features.notifications.service import NotificationService
from ..posts.models import BookPost
from ..books.models import Book, BookChapter


class FeedService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
        self.notification_service = NotificationService(
            db_session, current_user, cookies
        )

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
        statement = (
            select(BookPost)
            .order_by(desc(BookPost.created_at))
            .offset(offset)
            .limit(limit)
        )

        result = self.session.exec(statement)
        print("results", result)
        posts = list(result.all())
        print("posts", posts)

        return posts
