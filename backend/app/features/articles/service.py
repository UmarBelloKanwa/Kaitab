from fastapi import UploadFile, HTTPException
from sqlmodel import Session, select, func, literal
from app.features.auth.schemas import CurrentUser, UserCookies
from .models import Article, ArticleComment, ArticleReaction
from uuid import uuid4, UUID
from typing import List
from app.features.notifications.service import NotificationService
from app.core.config import FRONTEND_URL
from ..authors.service import AuthorService
from ..files.constants import Buckets
from ..files.service import FileService
from ..posts.schemas import CommentCreate
from ..authors.schemas import AuthorProfileResponse
from ..cortex.service import CortexService
from ..subscriptions.service import SubscriptionService
from ..subscriptions.constant import SubscriptionPlanType

class ArticleService:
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

        self.author_service = AuthorService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

    
    async def upload(self, file_service: FileService, file: UploadFile, folder="articles") -> str:
        # Generate unique filename
        ext = file.filename.split(".")[-1]
        file_path = f"{folder}/{uuid4()}.{ext}"

        # Read file bytes
        data = await file.read()

        # Upload 
        public_url = await file_service.upload_file_get_url(
            path = file_path,
            file=data,
            bucket_name= Buckets.PUBLIC_ASSETS
        )

        if not public_url:  # you can check `result.get('error')` in old SDKs
            raise Exception("Failed to upload file to Supabase")

        # Get public URL
        return public_url
    
    def replace_image_urls(self, node, replacements):
        if isinstance(node, dict):
            if node.get("type") == "image" and node.get("attrs", {}).get("src") in replacements:
                node["attrs"]["src"] = replacements[node["attrs"]["src"]]
            for k, v in node.items():
                node[k] = self.replace_image_urls(v, replacements)
        elif isinstance(node, list):
            node = [self.replace_image_urls(child, replacements) for child in node]
        return node

    def extract_content_preview(self, tiptap_json: dict, length=200) -> str:
        def find_first_paragraph(node):
            """Find the first paragraph node with actual text."""
            if not isinstance(node, dict):
                return None

            # If this is a paragraph and contains text nodes
            if node.get("type") == "paragraph" and node.get("content"):
                text_parts = []
                for c in node["content"]:
                    if isinstance(c, dict) and c.get("type") == "text":
                        text_parts.append(c.get("text", ""))
                full_text = " ".join(text_parts).strip()
                if full_text:
                    return full_text

            # Otherwise search deeper
            if "content" in node:
                for child in node["content"]:
                    result = find_first_paragraph(child)
                    if result:
                        return result
            return None

        paragraph = find_first_paragraph(tiptap_json)
        if not paragraph:
            return ""

        # clean spacing
        paragraph = " ".join(paragraph.split())

        # trim to substack-like length
        if len(paragraph) > length:
            return paragraph[:length].rsplit(" ", 1)[0] + "…"  # cut cleanly at word boundary
        else:
            return paragraph


    async def publish_article(
        self,
        is_free: bool,
        title: str,
        subtitle: str,
        content: dict,
        files: List[UploadFile],
        temp_urls: List[str],
    ):
        file_service = FileService(
            session=self.session,
            current_user=self.current_user,
        )

        uploaded_urls = {}

        for i, file in enumerate(files):
            temp_url = temp_urls[i]  # blob URL from frontend
            public_url = await self.upload(
                file_service=file_service,
                file=file,
            )
            uploaded_urls[temp_url] = public_url
        
        updated_content: dict = self.replace_image_urls(content, uploaded_urls)

        # Ensure author profile exists
        try:
            author = await self.author_service.get_current_author()
        except ValueError:
            print("Exception occured")
            author = None

        if not author:
            # Create a basic author profile if not exists
            author = self.author_service.create_author_profile()
        
        # print("last", author)
        preview_text = self.extract_content_preview(updated_content)
        
        article = Article(
            author_public_id=author.public_id,
            title=title,
            subtitle=subtitle,
            content=updated_content,
            preview_text=preview_text,
            author=author,
            is_free=is_free,
            # cover_photo_url=cover_photo_url
        )

        self.session.add(article)
        self.session.commit()
        self.session.refresh(article)

        cortex_service = CortexService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )
        cortex_service.article_json_to_chunks(
            author_id=author.public_id,
            article_id=article.id,
            article_json=updated_content,
        )

        article_dict = article.model_dump(exclude={"author"})
        article_dict["author"] = AuthorProfileResponse.model_validate(author).model_dump()
        
        return article_dict

    async def get_author_article(self, author_handle: str, article_public_id: UUID):
        user_public_id = getattr(self.current_user, "sub", None)

        # Check author exists
        author = self.author_service.check_author_by_handle(author_handle)

        # Subquery to count likes
        like_counts_subq = (
            select(
                ArticleReaction.article_public_id,
                func.count(ArticleReaction.id).label("like_count"),
            )
            .group_by(ArticleReaction.article_public_id)
            .subquery()
        )

        # Subquery to count comments
        comment_counts_subq = (
            select(
                ArticleComment.article_public_id,
                func.count(ArticleComment.id).label("comment_count"),
            )
            .group_by(ArticleComment.article_public_id)
            .subquery()
        )

        # Base query: Select the article + counts
        statement = (
            select(
                Article,
                like_counts_subq.c.like_count,
                comment_counts_subq.c.comment_count,
            )
            .where(
                Article.public_id == article_public_id,
                Article.author_public_id == author.public_id,
            )
            .outerjoin(
                like_counts_subq,
                Article.public_id == like_counts_subq.c.article_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                Article.public_id == comment_counts_subq.c.article_public_id,
            )
        )

        # Liked by user info
        if user_public_id:
            user_likes_subq = (
                select(ArticleReaction.article_public_id)
                .where(ArticleReaction.user_public_id == user_public_id)
                .subquery()
            )

            statement = statement.add_columns(
                Article.public_id.in_(
                    select(user_likes_subq.c.article_public_id)
                ).label("liked_by_user")
            )
        else:
            statement = statement.add_columns(
                literal(False).label("liked_by_user")
            )

        # Execute
        row = self.session.exec(statement).first()
        if not row:
            raise HTTPException(status_code=404, detail="Article not found")

        article, like_count, comment_count, liked_by_user = row

        subscription_service = SubscriptionService(
            cookies=self.cookies,
            current_user=self.current_user,
            db_session=self.session,
        )

        is_free = article.is_free
        has_access = is_free
        subscription_plan = None

        if not is_free and self.current_user:
            subscription_plan =  subscription_service.get_subscription_plan_type(
                author_public_id=article.author_public_id
            )
            has_access = subscription_plan == SubscriptionPlanType.paid
        
        # print("is_free", is_free, "has_access", has_access)
        # print("subscription_plan ", subscription_plan )

        # Prepare response
        article_data = article.model_dump(
            exclude=["id", "comments", "likes"]  # exclude what you don't need
        )
        
        article_data["is_free"] = is_free
        article_data["subscription_plan"] = subscription_plan
        article_data["requires_upgrade"] = (
            not is_free and subscription_plan == SubscriptionPlanType.free
        )
        article_data["is_locked"] = not has_access

        article_data["content"] = article.content if has_access else {}
        article_data["author"] = author.model_dump(exclude=["id"])
        article_data["like_count"] = like_count or 0
        article_data["comment_count"] = comment_count or 0
        article_data["liked_by_user"] = bool(liked_by_user)

        return article_data
    
    def get_article_comments(self, article_public_id: UUID):
        statement = select(ArticleComment).where(
            ArticleComment.article_public_id == article_public_id
        )
        results = self.session.exec(statement).all()

        comments = []
        for comment in results:
            comments.append(
                {
                    "public_id": str(comment.id),
                    "user": {
                        "public_id": comment.user.public_id if comment.user else None,
                        "name": comment.user.full_name if comment.user else "Unknown",
                    },
                    "comment_text": comment.comment_text,
                    "created_at": comment.created_at.isoformat(),
                }
            )
        return comments
    

    def make_like_to_article(self, article_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        # 1. Ensure the post exists
        post = self.session.exec(
            select(Article).where(Article.public_id == article_public_id)
        ).first()

        if not post:
            raise HTTPException(status_code=404, detail="Article not found")

        # 2. Check if already liked
        existing = self.session.exec(
            select(ArticleReaction).where(
                ArticleReaction.article_public_id == article_public_id,
                ArticleReaction.user_public_id == self.current_user.sub,
            )
        ).first()

        if existing:
            return existing  # already liked

        # 3. Create new like
        like = ArticleReaction(
            article_public_id=article_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(like)
        self.session.commit()
        self.session.refresh(like)
        return like
    
    def remove_like_on_article(self, article_public_id: UUID):
        if not self.current_user: 
            return HTTPException(status_code=401, detail="User is not login")

        statement = select(ArticleReaction).where(
            ArticleReaction.article_public_id == article_public_id,
            ArticleReaction.user_public_id == self.current_user.sub,
        )
        like = self.session.exec(statement).first()

        if not like:
            raise ValueError("Not liked on this Article")

        self.session.delete(like)
        self.session.commit()
        return {"status": "unliked"}
    
    async def post_article_comment(self, article_public_id: UUID, comment: CommentCreate):
        statement = select(Article).where(
            Article.public_id == article_public_id
        )
        article = self.session.exec(statement).first()

        if not article:
            raise ValueError("Article not found")

        new_comment = ArticleComment(
            user_public_id=self.current_user.sub,
            comment_text=comment.comment_text,
            article_public_id=article.public_id,
        )

        self.session.add(new_comment)
        self.session.commit()
        self.session.refresh(new_comment)

        comment_dict =  {
            "public_id": str(new_comment.id),
            "user": {
                    "public_id": new_comment.user.public_id if new_comment.user else None,
                    "name": new_comment.user.full_name if new_comment.user else "Unknown",
            },
            "comment_text": new_comment.comment_text,
            "created_at": new_comment.created_at.isoformat(),
        }

        try: 
            author = await self.author_service.get_current_author()
        except:
            author = None

        if (author and article.author_public_id == author.public_id):
            print("The author of the article is commented")
            return comment_dict

        await self.notification_service.create_notification(
            user_public_id=article.author_public_id,
            title="New comment on your Article",
            message=f"You have a new comment on Article",
            payload=[
                {
                    "type": "text",
                    "value": "You have a new comment on your Article",
                },
                {
                    "type": "text",
                    "text": article.title or article.subtitle or "View it",
                },
            ],
        )

        return comment_dict
    
    async def remove_article_comment(self, comment_id: int):
        # Find the comment
        statement = select(ArticleComment).where(
            ArticleComment.id == comment_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise ValueError("Comment not found")

        # Check permissions: only comment owner or post author can delete
        article = self.session.exec(
            select(Article).where(Article.public_id == comment.article_public_id)
        ).first()
        if not article:
            raise ValueError("Article not found")

        try: 
            author = await self.author_service.get_current_author()
        except:
            author = None
        if (
            comment.user_public_id != self.current_user.sub
            and (author and article.author_public_id == author.public_id)
        ):
            raise PermissionError("You are not allowed to delete this comment")

        # Remove it
        self.session.delete(comment)
        self.session.commit()

        return {"message": "Comment deleted successfully"}

 


