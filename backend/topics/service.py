from fastapi import HTTPException, status
from sqlmodel import Session, select, col
from collections import defaultdict
from ..auth.schemas import CurrentUser, UserCookies
from ..users.models import User
from .models import Topic, UserTopicLink, Category
from ..auth import utils
from .schemas import AddTopic


class TopicService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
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

    def add_user_topics(self, data: AddTopic):
        user = self.session.exec(
            select(User).where(User.public_id == self.current_user.sub)
        ).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        for topic in data.topics:
            exists = self.session.exec(
                select(UserTopicLink).where(
                    UserTopicLink.user_id == user.id,
                    UserTopicLink.topic_id == topic.id,
                )
            ).first()

            if not exists:
                link = UserTopicLink(user_id=user.id, topic_id=topic.id)
                self.session.add(link)

        self.session.commit()
        self.session.refresh(user)

        access_token = utils.create_access_token(
            subject=user.public_id, is_profile_completed="true"
        )
        return user, access_token
