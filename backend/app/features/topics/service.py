from fastapi import HTTPException, status
from sqlmodel import Session, select, col, delete
from collections import defaultdict
from ..auth.schemas import CurrentUser, UserCookies
from ..users.models import User
from .models import Topic, UserTopicLink, Category
from .schemas import AddTopic
from typing import List
from uuid import UUID


class TopicService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    def search_user_topics(self, query: str | None = None) -> dict[str, list[dict]]:
        statement = select(Topic, Category).join(Category)
        if query:
            statement = statement.where(col(Topic.name).contains(query))
        results = self.session.exec(statement).all()

        # Group by category name
        grouped = defaultdict(list)
        for topic, category in results:
            grouped[category.name].append(
                {"id": topic.id, "name": topic.name, "category_id": topic.category_id}
            )

        return dict(grouped)

    def add_user_topics(self, topics: List[Topic], user_public_id: UUID | None = None):

        uu_id = user_public_id or self.current_user.sub
        user = self.session.exec(
            select(User).where(User.public_id == uu_id)
        ).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        

        topic_ids = [topic.id for topic in topics]

        for topic_id in topic_ids:
            exists = self.session.exec(
                select(UserTopicLink).where(
                    UserTopicLink.user_id == user.id,
                    UserTopicLink.topic_id == topic_id,
                )
            ).first()

            if not exists:
                link = UserTopicLink(user_id=user.id, topic_id=topic_id)
                self.session.add(link)

        self.session.commit()
        self.session.refresh(user)


        return user
    
    def update_user_topics(self, topics: List[Topic]):
        # Fetch the user
        user_id = self.current_user.sub
        user = self.session.exec(select(User).where(User.public_id == user_id)).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )

        topic_ids = [topic.id for topic in topics]

        # Validate that topics exist
        existing_topics = self.session.exec(
            select(Topic.id).where(col(Topic.id).in_(topics))
        ).all()
        missing = set(topic_ids) - set(existing_topics)
        if missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid topic IDs: {list(missing)}",
            )

        # Delete old topic links
        old = self.session.exec(
            select(UserTopicLink).where(UserTopicLink.user_id == user.id)
        )
        if old:
            self.session.delete(old)

        # Add new topic links
        for topic_id in topic_ids:
            if topic_id is None:
                continue

            link = UserTopicLink(user_id=user.id, topic_id=topic_id)
            self.session.add(link)

        self.session.commit()
        self.session.refresh(user)
        return user
    
    def list_all_topics(self) -> List[Topic]:
        topics = self.session.exec(select(Topic)).all()
        return list(topics)
