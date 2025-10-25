from fastapi import HTTPException
from sqlmodel import Session, select, func, desc, literal
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.database import engine
from .schemas import (
    BookPostCommentCreate,
    CommentCreate
)
from ..books.models import Book
from .models import (
    BookPost,
    BookPostLike,
    BookPostComment,
)
from app.core.database import supabase
from uuid import UUID
from typing import List
from ..books.robook_ai import generate_social_post
from app.features.notifications.service import NotificationService
from app.core.config import FRONTEND_URL
from random import sample, shuffle


class PostService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
        self.notification_service = NotificationService(
            db_session, current_user, cookies
        )

        if not supabase:
            raise ValueError("An internal error occured")

        self.bucket = supabase.storage.from_("books")

    @staticmethod
    def create_daily_book_posts():
        print("Call to create post")
        with Session(engine) as session:
            books = session.exec(select(Book)).all()

            for book in books:
                chapters = list(book.chapters)
                print(f"Book: {book.name}, Chapters found: {len(chapters)}")
                if not chapters:
                    print("No chapters found, skipping...", chapters)
                    continue  # skip books with no chapters

                if len(chapters) > 3:
                    chapters_to_use = sample(chapters, 3)
                else:
                    chapters_to_use = chapters

                # Shuffle chapters to create a varied combination
                shuffle(chapters_to_use)

                # Combine content from all selected chapters
                combined_content = ""
                combined_title = ""
                for chapter in chapters_to_use:
                    combined_content += f"{chapter.title}:\n{chapter.content}\n\n"
                    combined_title += f"{chapter.title} "

                content = generate_social_post(
                    chapter_content={"book_content": combined_content},
                    book_name=book.name,
                    chapter_title=combined_title.strip(),
                )

                if content:
                    post = BookPost(
                        book_public_id=book.public_id,
                        content=content,
                    )
                    session.add(post)

            session.commit()

    async def add_book_post_comment(self, post_public_id: UUID, comment: CommentCreate):
        statement = select(BookPost).where(
            BookPost.public_id == post_public_id
        )
        post = self.session.exec(statement).first()

        if not post:
            raise ValueError("Post not found")

        new_comment = BookPostComment(
            user_public_id=self.current_user.sub,
            comment_text=comment.comment_text,
            post_public_id=post.public_id,
        )

        self.session.add(new_comment)
        self.session.commit()
        self.session.refresh(new_comment)

        comment_dict =  {
            "public_id": str(new_comment.public_id),
            "user": {
                    "public_id": new_comment.user.public_id if new_comment.user else None,
                    "name": new_comment.user.full_name if new_comment.user else "Unknown",
            },
            "comment_text": new_comment.comment_text,
            "created_at": new_comment.created_at.isoformat(),
        }

        if (
            post.book_public_id == self.current_user.sub
            or post.book.user_public_id == self.current_user.sub
        ):
            print("The author of the post is commented")

            return comment_dict

        await self.notification_service.create_notification(
            user_public_id=post.book.user_public_id,
            title="New comment on your Robook post",
            message=f"You have a new comment on your book post",
            payload=[
                {
                    "type": "text",
                    "value": "You have a new comment on your Robook post",
                },
                {
                    "type": "link",
                    "text": "View Post",
                    "url": f"{FRONTEND_URL}posts/{post.public_id}",
                },
            ],
        )

        return comment

    async def remove_book_post_comment(self, comment_public_id: UUID):
        # Find the comment
        statement = select(BookPostComment).where(
            BookPostComment.public_id == comment_public_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise ValueError("Comment not found")

        # Check permissions: only comment owner or post author can delete
        post = self.session.exec(
            select(BookPost).where(BookPost.public_id == comment.post_public_id)
        ).first()
        if not post:
            raise ValueError("Post not found")

        if (
            comment.user_public_id != self.current_user.sub
            and post.book.user_public_id != self.current_user.sub
        ):
            raise PermissionError("You are not allowed to delete this comment")

        # Remove it
        self.session.delete(comment)
        self.session.commit()

        return {"message": "Comment deleted successfully"}

    async def list_book_post_comments(self, book_slug: str, post_public_id: UUID):
        statement = select(BookPostComment).where(
            BookPostComment.post_public_id == post_public_id
        )
        results = self.session.exec(statement).all()

        comments = []
        for comment in results:
            comments.append(
                {
                    "public_id": str(comment.public_id),
                    "user": {
                        "public_id": comment.user.public_id if comment.user else None,
                        "name": comment.user.full_name if comment.user else "Unknown",
                    },
                    "comment_text": comment.comment_text,
                    "created_at": comment.created_at.isoformat(),
                }
            )
        return comments

    async def add_like_on_book_post(self, post_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        # 1. Ensure the post exists
        post = self.session.exec(
            select(BookPost).where(BookPost.public_id == post_public_id)
        ).first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # 2. Check if already liked
        existing = self.session.exec(
            select(BookPostLike).where(
                BookPostLike.post_public_id == post_public_id,
                BookPostLike.user_public_id == self.current_user.sub,
            )
        ).first()

        if existing:
            return existing  # already liked

        # 3. Create new like
        like = BookPostLike(
            post_public_id=post_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(like)
        self.session.commit()
        self.session.refresh(like)
        return like

    async def remove_like_on_book_post(self, post_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        statement = select(BookPostLike).where(
            BookPostLike.post_public_id == post_public_id,
            BookPostLike.user_public_id == self.current_user.sub,
        )
        like = self.session.exec(statement).first()

        if not like:
            raise ValueError("Not liked this post")

        self.session.delete(like)
        self.session.commit()
        return {"status": "unliked"}

    async def amounts_of_likes_on_book_post(self, post_public_id: UUID):
        statement = select(func.count()).where(
            BookPostLike.post_public_id == post_public_id
        )
        count = self.session.exec(statement).one()
        return {"post_public_id": str(post_public_id), "like_count": count}
    
    async def get_book_posts(self, book_slug: str, limit: int = 10, offset: int = 0):
        user_public_id = getattr(self.current_user, "sub", None)

        # Fetch the book
        book = self.session.scalar(select(Book).where(Book.slug == book_slug))
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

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

        # Base query
        statement = (
            select(
                BookPost,
                like_counts_subq.c.like_count,
                comment_counts_subq.c.comment_count,
            )
            .where(BookPost.book_public_id == book.public_id)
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

        # If user is authenticated, add liked_by_user info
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
            # If user not logged in, default liked_by_user to False
            statement = statement.add_columns(literal(False).label("liked_by_user"))

        results = []
        for row in self.session.exec(statement):
            post, like_count, comment_count, liked_by_user = row
            post_data = post.model_dump(exclude=["id", "comments", "likes"])
            post_data["like_count"] = like_count or 0
            post_data["comment_count"] = comment_count or 0
            post_data["liked_by_user"] = bool(liked_by_user)
            results.append(post_data)

        return results
    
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

    async def get_book_post(self, book_slug: str, post_public_id: str):
        user_public_id = getattr(self.current_user, "sub", None)

        # Fetch the book
        book = self.session.scalar(select(Book).where(Book.slug == book_slug))
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        # Subquery to count likes
        like_counts_subq = (
            select(
                BookPostLike.post_public_id,
                func.count(BookPostLike.id).label("like_count"),
            )
            .group_by(BookPostLike.post_public_id)
            .subquery()
        )

        # Subquery to count comments
        comment_counts_subq = (
            select(
                BookPostComment.post_public_id,
                func.count(BookPostComment.id).label("comment_count"),
            )
            .group_by(BookPostComment.post_public_id)
            .subquery()
        )

        # Base statement for the single post
        statement = (
            select(
                BookPost,
                like_counts_subq.c.like_count,
                comment_counts_subq.c.comment_count,
            )
            .where(
                BookPost.public_id == post_public_id,
                BookPost.book_public_id == book.public_id,
            )
            .outerjoin(
                like_counts_subq,
                BookPost.public_id == like_counts_subq.c.post_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                BookPost.public_id == comment_counts_subq.c.post_public_id,
            )
        )

        # Add liked_by_user info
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
        row = self.session.exec(statement).first()
        if not row:
            raise HTTPException(status_code=404, detail="Post not found")

        post, like_count, comment_count, liked_by_user = row
        post_data = post.model_dump(exclude=["id", "comments", "likes"])
        post_data["like_count"] = like_count or 0
        post_data["comment_count"] = comment_count or 0
        post_data["liked_by_user"] = bool(liked_by_user)

        return post_data
