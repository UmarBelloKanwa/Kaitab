from fastapi import HTTPException
from sqlmodel import Session, select, case, func, desc, literal
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.database import engine
from .schemas import (
    AuthorPostCommentCreate,
    CommentCreate
)
from ..books.models import Book
from ..authors.models import AuthorProfile
from .models import (
    AuthorPost,
    AuthorPostLike,
    AuthorPostComment,
)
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

    @staticmethod
    def create_daily_author_posts():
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
                    post = AuthorPost(
                        book_public_id=book.public_id,
                        is_book_post=True,
                        is_human=False,
                        content=content,
                    )
                    session.add(post)

            session.commit()

    async def add_author_post_comment(self, post_public_id: UUID, comment: CommentCreate):
        statement = select(AuthorPost).where(
            AuthorPost.public_id == post_public_id
        )
        post = self.session.exec(statement).first()

        if not post:
            raise ValueError("Post not found")

        new_comment = AuthorPostComment(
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

    async def remove_author_post_comment(self, comment_public_id: UUID):
        # Find the comment
        statement = select(AuthorPostComment).where(
            AuthorPostComment.public_id == comment_public_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise ValueError("Comment not found")

        # Check permissions: only comment owner or post author can delete
        post = self.session.exec(
            select(AuthorPost).where(AuthorPost.public_id == comment.post_public_id)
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

    async def list_author_post_comments(self, author_handle: str, post_public_id: UUID):
        statement = select(AuthorPostComment).where(
            AuthorPostComment.post_public_id == post_public_id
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

    async def add_like_on_author_post(self, post_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        # 1. Ensure the post exists
        post = self.session.exec(
            select(AuthorPost).where(AuthorPost.public_id == post_public_id)
        ).first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # 2. Check if already liked
        existing = self.session.exec(
            select(AuthorPostLike).where(
                AuthorPostLike.post_public_id == post_public_id,
                AuthorPostLike.user_public_id == self.current_user.sub,
            )
        ).first()

        if existing:
            return existing  # already liked

        # 3. Create new like
        like = AuthorPostLike(
            post_public_id=post_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(like)
        self.session.commit()
        self.session.refresh(like)
        return like

    async def remove_like_on_author_post(self, post_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        statement = select(AuthorPostLike).where(
            AuthorPostLike.post_public_id == post_public_id,
            AuthorPostLike.user_public_id == self.current_user.sub,
        )
        like = self.session.exec(statement).first()

        if not like:
            raise ValueError("Not liked this post")

        self.session.delete(like)
        self.session.commit()
        return {"status": "unliked"}

    async def amounts_of_likes_on_author_post(self, post_public_id: UUID):
        statement = select(func.count()).where(
            AuthorPostLike.post_public_id == post_public_id
        )
        count = self.session.exec(statement).one()
        return {"post_public_id": str(post_public_id), "like_count": count}
    
    async def get_author_posts(
        self,
        author_handle: str,
        limit: int = 10,
        offset: int = 0,
    ):
        # Subquery: author public_id by handle
        author_subq = (
            select(AuthorProfile.public_id.label("author_public_id"))
            .where(AuthorProfile.handle == author_handle)
            .subquery()
        )

        # Like counts per post
        like_counts = (
            select(
                AuthorPostLike.post_public_id,
                func.count(AuthorPostLike.id).label("like_count")
            )
            .group_by(AuthorPostLike.post_public_id)
            .subquery()
        )

        # Comment counts per post
        comment_counts = (
            select(
                AuthorPostComment.post_public_id,
                func.count(AuthorPostComment.id).label("comment_count")
            )
            .group_by(AuthorPostComment.post_public_id)
            .subquery()
        )

        # Posts liked by current user
        if self.current_user:
            user_likes = (
                select(AuthorPostLike.post_public_id.label("post_public_id"))
                .where(AuthorPostLike.user_public_id == self.current_user.sub)
                .subquery()
            )
        else:
            from sqlalchemy.dialects.postgresql import UUID
            # Create empty subquery with UUID column
            user_likes = (
                select(
                    literal(None, type_=UUID).label("post_public_id")
                )
                .where(False)
                .subquery()
            )
        # Main query
        statement = (
            select(
                AuthorPost,  # selects all columns from authorpost
                func.coalesce(like_counts.c.like_count, 0).label("like_count"),
                func.coalesce(comment_counts.c.comment_count, 0).label("comment_count"),
                (
                    case(
                        (user_likes.c.post_public_id.isnot(None), True),
                        else_=False
                    )
                ).label("liked_by_user"),
            )
            .join(author_subq, AuthorPost.author_public_id == author_subq.c.author_public_id)
            .outerjoin(like_counts, AuthorPost.public_id == like_counts.c.post_public_id)
            .outerjoin(comment_counts, AuthorPost.public_id == comment_counts.c.post_public_id)
            .outerjoin(user_likes, AuthorPost.public_id == user_likes.c.post_public_id)
            .order_by(AuthorPost.created_at.desc())
            .limit(limit)
            .offset(offset)
            .options(
                selectinload(AuthorPost.book),
            )
        )

        results = self.session.exec(statement).all()

        #print(results)

        formatted = []
        for row in results:
            post, like_count, comment_count, liked_by_user = row
            #print("Post", post.book)
            book_dict = post.book.model_dump() if post.book else None
            if book_dict:
                book_dict["topics"] = [topic.name for topic in post.book.topics]
                book_dict["custom_topics"] = [topic["name"] for topic in post.book.custom_topics]

            formatted.append({
                **post.model_dump(),        # SQLModel → dict
                "like_count": like_count,
                "book": book_dict,
                "comment_count": comment_count,
                "liked_by_user": liked_by_user,
            })

        return formatted
    
    async def get_all_authors_posts(self, limit: int = 10, offset: int = 0):
        statement = (
            select(AuthorPost)
            .options(selectinload(AuthorPost.author), selectinload(AuthorPost.book))   # ← Load author
            .order_by(desc(AuthorPost.created_at))
            .offset(offset)
            .limit(limit)
        )

        result = self.session.exec(statement)

        posts = list(result.all())
        # print("posts", posts)

        return posts

    async def get_author_post(self, author_handle: str, post_public_id: str):
        user_public_id = getattr(self.current_user, "sub", None)

        # Fetch the book
        author = self.session.scalar(select(AuthorProfile).where(AuthorProfile.handle == author_handle))
        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        # Subquery to count likes
        like_counts_subq = (
            select(
                AuthorPostLike.post_public_id,
                func.count(AuthorPostLike.id).label("like_count"),
            )
            .group_by(AuthorPostLike.post_public_id)
            .subquery()
        )

        # Subquery to count comments
        comment_counts_subq = (
            select(
                AuthorPostComment.post_public_id,
                func.count(AuthorPostComment.id).label("comment_count"),
            )
            .group_by(AuthorPostComment.post_public_id)
            .subquery()
        )

        # Base statement for the single post
        statement = (
            select(
                AuthorPost,
                like_counts_subq.c.like_count,
                comment_counts_subq.c.comment_count,
            )
            .where(
                AuthorPost.public_id == post_public_id,
                AuthorPost.author_public_id == author.public_id,
            )
            .outerjoin(
                like_counts_subq,
                AuthorPost.public_id == like_counts_subq.c.post_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                AuthorPost.public_id == comment_counts_subq.c.post_public_id,
            )
            .options(
                selectinload(AuthorPost.book),
            )
        )

        # Add liked_by_user info
        if user_public_id:
            user_likes_subq = (
                select(AuthorPostLike.post_public_id)
                .where(AuthorPostLike.user_public_id == user_public_id)
                .subquery()
            )
            statement = statement.add_columns(
                AuthorPost.public_id.in_(select(user_likes_subq.c.post_public_id)).label("liked_by_user")
            )
        else:
            statement = statement.add_columns(literal(False).label("liked_by_user"))

        # Execute query
        row = self.session.exec(statement).first()
        if not row:
            raise HTTPException(status_code=404, detail="Post not found")

        post, like_count, comment_count, liked_by_user = row
        
        post_data = post.model_dump(exclude=["id", "comments", "likes"])
        book_dict = post.book.model_dump() if post.book else None
        if book_dict:
            book_dict["topics"] = [topic.name for topic in post.book.topics]
            book_dict["custom_topics"] = [topic["name"] for topic in post.book.custom_topics]
        
        post_data["book"] = book_dict,
        post_data["author"] = author.model_dump(exclude=["id"])
        post_data["like_count"] = like_count or 0
        post_data["comment_count"] = comment_count or 0
        post_data["liked_by_user"] = bool(liked_by_user)

        return post_data
