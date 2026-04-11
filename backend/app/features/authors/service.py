from fastapi import HTTPException, UploadFile, File
from sqlmodel import Session, select, col, func
from sqlalchemy.orm import selectinload
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UpdateAuthorProfile
from ..users.models import (
    User,
)
from ..books.models import Book 
from .models import AuthorProfile, AuthorFollower
from ..files.constants import Buckets
import uuid
from uuid import UUID
import re
from ..files.service import FileService
from ..cortex.models import Cortex, CortexSetting
from ..articles.models import Article, ArticleComment, ArticleReaction, Collection
from ..subscriptions.models import Subscription
from ..subscriptions.constant import SubscriptionPlanType
from ..subscriptions.service import SubscriptionService
from typing import List


class AuthorService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

        self.subscription_service = SubscriptionService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies
        )

    def slugify_name(self, name: str) -> str:
        """Turn any name into a URL-safe base handle."""
        s = name.lower().strip()
        s = re.sub(r'[^a-z0-9]+', '', s)  # remove spaces, symbols
        return s or "user"  # fallback if name was empty or all symbols

    def generate_unique_handle(self, base_name: str) -> str:
        base = self.slugify_name(base_name)
        candidate = base
        counter = 1

        # keep looping until we find a handle that isn't taken
        while self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == candidate)
        ).first():
            candidate = f"{base}{counter}"
            counter += 1

        return candidate
    
    def get_author_by_handle(self, author_handle: str)-> AuthorProfile:
        author = self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == author_handle)
        ).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        
        return author

    def get_author(self, author_handle: str):
        # Subquery: count followers for this author
        # followers_subq = (
        #     select(func.count())
        #     .where(AuthorFollower.author_public_id == AuthorProfile.public_id)
        #     .scalar_subquery()
        # )

        subscribers_subq = (
            select(func.count())
            .where(Subscription.creator_id == AuthorProfile.public_id)
            .scalar_subquery()
        )
        

        # Main query: author + optional cortex + cortex settings + followers count
        statement = (
            select(
                AuthorProfile,
                Cortex,
                CortexSetting,
                # followers_subq.label("followers_count"),
                subscribers_subq.label("subscribers_count")
            )
            .join(Cortex, Cortex.author_public_id == AuthorProfile.public_id, isouter=True)
            .join(CortexSetting, CortexSetting.cortex_id == Cortex.id, isouter=True)
            .where(AuthorProfile.handle == author_handle)
        )

        result = self.session.exec(statement).first()
        if not result:
            return None

        author, cortex, cortex_setting, subscribers_count = result  # unpack results

        # Build author dict
        author_dict = author.model_dump(exclude=["id", "followers"])
        # author_dict["followers_count"] = followers_count or 0
        author_dict["subscribers_count"] = subscribers_count or 0
        author_dict["is_owner"] = False
        # author_dict["can_follow"] = True
        # author_dict["is_following"] = False

        author_dict["can_subscribe"] = True
        author_dict["is_subscribed"] = False

        if self.current_user:
            is_owner = author.user_public_id == self.current_user.sub
            author_dict["is_owner"] = is_owner

            subscription_plan =  self.subscription_service.get_subscription_plan_type(
                author_public_id=author.public_id
            )
            # author_dict["can_follow"] = not is_owner
            # author_dict["is_following"] = self.is_following(author.public_id) if not is_owner else False

            author_dict["can_subscribe"] = not is_owner
            author_dict["is_subscribed"] = self.subscription_service.is_subscribed(author.public_id) if not is_owner else False
            author_dict["requires_upgrade"] = subscription_plan == SubscriptionPlanType.free

            # Include cortex + settings only if owner
            if is_owner and cortex:
                cortex_data = cortex.model_dump(exclude=["id", "author_public_id"])
                if cortex_setting:
                    cortex_data["setting"] = cortex_setting.model_dump(exclude=["id", "cortex_id"])
                author_dict["cortex"] = cortex_data

        return author_dict

    def is_following(self, author_public_id: UUID) -> bool:
        statement = (
            select(AuthorFollower)
            .where(
                AuthorFollower.author_public_id == author_public_id,
                AuthorFollower.user_public_id == self.current_user.sub,
            )
        )
        result = self.session.exec(statement).first()
        return result is not None

    def create_author_profile(self):
        statement = select(User).where(User.public_id == self.current_user.sub)
        user = self.session.exec(statement).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id == self.current_user.sub
        )
        existing_profile = self.session.exec(statement).first()

        if existing_profile:
            return existing_profile

        if not user.full_name or not user.contact: # or not user.birth_date:
            raise HTTPException(
                status_code=400,
                detail="Incomplete user details to create author profile",
            )
        handle = self.generate_unique_handle(user.full_name)
        author_profile = AuthorProfile(
            user_public_id=self.current_user.sub,
            name=user.full_name,
            contact=user.contact,
            # birth_date=user.birth_date,
            handle=handle
        )

        self.session.add(author_profile)
        # self.session.commit()
        self.session.flush()
        
        from ..cortex.service import CortexService

        cortex_service = CortexService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

        cortex = cortex_service.create_cortex_for_author(author_profile)

        return author_profile

    async def update_author_profile(
        self,
        data: UpdateAuthorProfile,
        profile_picture: UploadFile = File(None),
        cover_photo: UploadFile = File(None),
    ):
        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id == self.current_user.sub
        )

        author = self.session.exec(statement).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
    
        if data.name:
            author.name = data.name
            user = self.session.exec(select(User).where(User.public_id == author.user_public_id)).first()
            if user: user.full_name = data.name
  
        if data.handle:
            author.handle = data.handle

        if data.birth_date:
            author.birth_date = data.birth_date
        
        user_public_id = self.current_user.sub
        storage_path = f"users/{user_public_id}/author"

        file_service = FileService(
            session=self.session,
            current_user=self.current_user,
        )
        
        get_file_extension = lambda filename: (
            filename.split(".")[-1] if "." in filename else ""
        )
        

        if cover_photo and data.cover_photo_name:
            cover_file: bytes = await cover_photo.read()
            cover_extension = get_file_extension(data.cover_photo_name)

            cover_url = await file_service.upload_file_get_url(
                path=f"{storage_path}/profile/cover.{cover_extension}",
                file=cover_file,
                bucket_name=Buckets.PUBLIC_ASSETS,
            )

            author.cover_photo = str(cover_url)

        if profile_picture and data.profile_picture_name:
            avatar_file: bytes = await profile_picture.read()
            avatar_extension = get_file_extension(data.profile_picture_name)
            avatar_url = await file_service.upload_file_get_url(
                path=f"{storage_path}/profile/avatar.{avatar_extension}",
                file=avatar_file,
                bucket_name=Buckets.PUBLIC_ASSETS,
            )

            author.profile_picture = str(avatar_url)

        if data.short_bio:
            author.short_bio = data.short_bio
        if data.location:
            author.location = data.location
        if data.expertise_area:
            author.expertise_area = data.expertise_area
        if data.about_self:
            author.about_self = data.about_self
        if data.social_links:
            author.social_links = data.social_links

        self.session.add(author)
        self.session.commit()
        self.session.refresh(author)
        return author

    async def follow_author(self, author_public_id: UUID):

        statement = select(AuthorProfile).where(
            AuthorProfile.public_id == author_public_id
        )
        author = self.session.exec(statement).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        
        # Ensure that a user cannot follow themselves
        if author.user_public_id == self.current_user.sub:
            raise HTTPException(status_code=400, detail="You cannot follow yourself")

        statement = select(AuthorFollower).where(
            (AuthorFollower.author_public_id == author_public_id)
            & (AuthorFollower.user_public_id == self.current_user.sub)
        )
        existing_follow = self.session.exec(statement).first()

        if existing_follow:
            return existing_follow

        new_follow = AuthorFollower(
            author_public_id=author_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(new_follow)
        self.session.commit()
        self.session.refresh(new_follow)
        return new_follow
    
    async def unfollow_author(self, author_public_id: UUID):
        statement = select(AuthorFollower).where(
            (AuthorFollower.author_public_id == author_public_id)
            & (AuthorFollower.user_public_id == self.current_user.sub)
        )
        existing_follow = self.session.exec(statement).first()

        if not existing_follow:
            raise HTTPException(status_code=404, detail="Follow relationship not found")

        self.session.delete(existing_follow)
        self.session.commit()
        return {"detail": "Successfully unfollowed the author"}
    
    
    async def get_authors_to_follow(self, limit: int = 10, offset: int = 0):
        # user_id = self.current_user.sub if self.current_user else uuid.uuid4()

        # Subquery: authors already followed by this user
        # followed_subq = (
        #     select(AuthorFollower.id)
        #     .where(
        #         AuthorFollower.author_public_id == AuthorProfile.public_id,
        #         AuthorFollower.user_public_id == user_id,
        #     )
        #     .exists()
        # )

        # subscribed_subq = (
        #     select(Subscription.id)
        #     .where(
        #         Subscription.creator_id == AuthorProfile.public_id,
        #         Subscription.user_id == user_id,
        #     )
        #     .exists()
        # )

        subscribers_count_subq = (
            select(
                Subscription.creator_id,
                func.count(Subscription.id).label("subscribers_count"),
            )
            .group_by(Subscription.creator_id)
            .subquery()
        )

        # followers_count_subq = (
        #     select(
        #         AuthorFollower.author_public_id,
        #         func.count(AuthorFollower.id).label("followers_count")
        #     )
        #     .group_by(AuthorFollower.author_public_id)
        #     .subquery()
        # )

        articles_count_subq = (
            select(
                Article.author_public_id,
                func.count(Article.id).label("articles_count")
            )
            .group_by(Article.author_public_id)
            .subquery()
        )

        statement = (
            select(
                AuthorProfile,
                #followers_count_subq.c.followers_count,
                subscribers_count_subq.c.subscribers_count,
                articles_count_subq.c.articles_count,
            )
            # .where(
            #     AuthorProfile.user_public_id != user_id,
            #     ~followed_subq,  # NOT FOLLOWED
            #     ~subscribed_subq  # NOT SUBSCRIBED
            # )
            # .join(
            #     followers_count_subq,
            #     followers_count_subq.c.author_public_id == AuthorProfile.public_id,
            #     isouter=True,
            # )
            .join(
                subscribers_count_subq,
                subscribers_count_subq.c.creator_id == AuthorProfile.public_id,
                isouter=True,
            )
            .join(
                articles_count_subq,
                articles_count_subq.c.author_public_id == AuthorProfile.public_id,
                isouter=True,
            )
            # Ranking strategy:
            # Popular authors first
            # Small randomness to avoid repetition
            .order_by(
                func.coalesce(subscribers_count_subq.c.subscribers_count, 0).desc(),
                #func.coalesce(followers_count_subq.c.followers_count, 0).desc(),
                func.random(),
            )
            .limit(limit)
            .offset(offset)
        )

        rows = self.session.exec(statement).all()
        if not rows:
            return []  # better UX than 404 for feeds

        authors_with_counts = []
        for author, subscribers_count, articles_count in rows:
            author_dict = author.model_dump()  # SQLModel + Pydantic v2

            author_dict["subscribers_count"] =  int(subscribers_count or 0)
            #author_dict["followers_count"] = int(followers_count or 0)
            author_dict["articles_count"] = int(articles_count or 0)

            authors_with_counts.append(author_dict)

        return authors_with_counts

    async def get_all_authors(
        self,
        limit: int = 10,
        offset: int = 0,
    ):
        user_id = self.current_user.sub if self.current_user else None

        # Subquery: followers count per author
        followers_count_subq = (
            select(
                AuthorFollower.author_public_id,
                func.count(AuthorFollower.id).label("followers_count"),
            )
            .group_by(AuthorFollower.author_public_id)
            .subquery()
        )

        subscribers_count_subq = (
            select(
                Subscription.creator_id,
                func.count(Subscription.id).label("subscribers_count"),
            )
            .group_by(Subscription.creator_id)
            .subquery()
        )

        # Subquery: books count per author
        articles_count_subq = (
            select(
                Article.author_public_id,
                func.count(Article.id).label("articles_count")
            )
            .group_by(Article.author_public_id)
            .subquery()
        )

        # Optional: is_following flag (only if user is authenticated)
        is_following_subq = None
        is_subscribed_subq = None
        if user_id:
            is_following_subq = (
                select(AuthorFollower.id)
                .where(
                    AuthorFollower.author_public_id == AuthorProfile.public_id,
                    AuthorFollower.user_public_id == user_id,
                )
                .exists()
            )

            is_subscribed_subq = (
                select(Subscription.id)
                .where(
                    Subscription.creator_id == AuthorProfile.public_id,
                    Subscription.user_id == user_id,
                )
                .exists()
            )

        statement = (
            select(
                AuthorProfile,
                followers_count_subq.c.followers_count,
                articles_count_subq.c.articles_count,
                is_following_subq.label("is_following") if is_following_subq else None,
                is_subscribed_subq.label("is_subscribed") if is_subscribed_subq else None,
            )
            .where(
                AuthorProfile.user_public_id != user_id
                if user_id
                else True
            )
            .join(
                followers_count_subq,
                followers_count_subq.c.author_public_id == AuthorProfile.public_id,
                subscribers_count_subq.c.author_public_id == AuthorProfile.public_id,
                isouter=True,
            )
            .join(
                articles_count_subq,
                articles_count_subq.c.author_public_id == AuthorProfile.public_id,
                isouter=True,
            )
            .order_by(
                func.coalesce(followers_count_subq.c.followers_count, 0).desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        rows = self.session.exec(statement).all()
        if not rows:
            return []

        authors = []
        for row in rows:
            author = row[0]
            followers_count = row[1]
            subscribers_count = row[2]
            articles_count = row[3]
            is_following = row[4] if user_id else False
            is_subscribed = row[5] if user_id else False

            author_dict = author.model_dump()
            author_dict["followers_count"] = int(followers_count or 0)
            author_dict["articles_count"] = int(articles_count or 0)
            author_dict["is_following"] = bool(is_following)
            author_dict["subscribers_count"] = int(subscribers_count or 0)
            author_dict["is_subscribed"] = bool(is_subscribed) 


            authors.append(author_dict)

        return authors


    async def get_author_books(self, author_handle: str, limit: int = 10, offset: int = 0):
        # Fetch author by handle
        author = self.check_author_by_handle(author_handle=author_handle)
        
        # Fetch author's books (with related data)
        statement = (
            select(Book)
            .where(Book.author_public_id == author.public_id)
            .options(
                selectinload(Book.comments),
                selectinload(Book.topics),
                # selectinload(Book.followers)
            )
            .limit(limit)
            .offset(offset)
        )

        books = self.session.exec(statement).all()

        # Enrich data for API response
        result = []
        for book in books:
            book_dict = book.model_dump()  # converts SQLModel → dict
            # book_dict["can_follow"] = True
            # book_dict["is_following"] = False

            # if self.current_user:
            #     book_dict["can_follow"] = self.current_user.sub != book.user_public_id
            #     book_dict["is_following"] = self.is_following_book(book.public_id)

            # topics from relationship
            book_dict["topics"] = [topic.name for topic in book.topics]

            # custom_topics stored as JSON list of dicts
            book_dict["custom_topics"] = [
                topic.get("name") for topic in book.custom_topics
            ] if book.custom_topics else []

            # followers count
            # book_dict["followers_count"] = len(book.followers)

            # comment count or objects if you want
            book_dict["comments_count"] = len(book.comments)

            result.append(book_dict)

        return result

    async def get_book_by_author_and_slug(self, author_handle: str, book_slug: str):
        # Find the author first
        author = self.check_author_by_handle(author_handle=author_handle)

        # Now select the book belonging to this author using slug
        statement = (
            select(Book)
            .where(
                Book.author_public_id == author.public_id,
                Book.slug == book_slug
            )
            .options(
                selectinload(Book.comments),
                selectinload(Book.topics),
            )
        )

        book = self.session.exec(statement).first()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        # Convert to dict
        book_dict = book.model_dump()

        # Follow state defaults
        # book_dict["can_follow"] = True
        # book_dict["is_following"] = False

        # Apply user follow logic if authenticated
        # if self.current_user:
        #     book_dict["can_follow"] = self.current_user.sub != book.user_public_id
        #     book_dict["is_following"] = self.is_following_book(book.public_id)

        # topics (relationship)
        book_dict["topics"] = [topic.name for topic in book.topics]

        # custom topics from JSON list
        book_dict["custom_topics"] = [
            t.get("name") for t in book.custom_topics
        ] if book.custom_topics else []

        # counts
        # book_dict["followers_count"] = len(book.followers)
        book_dict["comments_count"] = len(book.comments)
        book_dict["author"] = author.model_dump(exclude=["id"])

        return book_dict
    
    async def get_book_comments_by_author_and_slug(self, author_handle: str, book_slug: str):
        # Find the author first
        author = self.check_author_by_handle(author_handle=author_handle)

        # Now select the book belonging to this author using slug
        statement = (
            select(Book)
            .where(
                Book.author_public_id == author.public_id,
                Book.slug == book_slug
            )
            .options(
                selectinload(Book.comments)
            )
        )

        book = self.session.exec(statement).first()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        
        

        # Return comments
        return book.comments
    
    async def get_current_author(self):
        if self.current_user is None:
            raise HTTPException(status_code=401, detail="User not found")

        
        statement = (
            select(AuthorProfile)
            .options(
                selectinload(AuthorProfile.cortex)
                .selectinload(Cortex.setting)
            )
            .where(AuthorProfile.user_public_id == self.current_user.sub) #user_public_id

        )
        author = self.session.exec(statement).first()

        if not author:
            raise ValueError("Author not found")
        return author
    
    # Articles
    def check_author_by_handle(self, author_handle: str) -> AuthorProfile:
        author = self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == author_handle)
        ).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        
        return author

    
    def get_author_articles_list(
        self,
        author_handle: str,
        limit: int = 10,
        offset: int = 0
    ) -> List[dict]:
        # Check that author exists
        author = self.check_author_by_handle(author_handle)

        # Build the query
        statement = (
            select(
                Article
                # .public_id,
                # Article.title,
                # Article.subtitle,
                # Article.preview_text,
                # Article.cover_photo_url,
                # Article.created_at,
            )
            .where(Article.author_public_id == author.public_id)
            .order_by(Article.created_at.desc())  # newest first
            .limit(limit)
            .offset(offset)
        )

        # Execute and return
        result = self.session.exec(statement).all()

        # Convert each row to dict if needed
        articles = [
            {
                "public_id": row.public_id,
                "title": row.title,
                "subtitle": row.subtitle,
                "preview_text": row.preview_text,
                "is_free": row.is_free,
                "cover_photo_url": row.cover_photo_url,
                "created_at": row.created_at,
            }
            for row in result
        ]

        return articles
       
    