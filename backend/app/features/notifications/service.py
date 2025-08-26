from fastapi import Request
from .models import Notification, user_queues
from ..auth.schemas import CurrentUser, UserCookies
from sqlmodel import Session, select, col
import json, asyncio


class NotificationService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    async def stream_notification(self, request: Request):
        user_id = self.current_user.sub
        queue = user_queues[user_id]

        while True:
            if await request.is_disconnected():
                break
            data = await queue.get()
            print("before", data)
            if data["user_id"] == user_id:  # Send only user-specific notifications
                print("after", data)
                yield f"data: {json.dumps(data)}\n\n"
                await asyncio.sleep(0.1)

    async def create_notification(
        self,
        title: str,
        message: str,
        payload: list[dict] | None = None,
    ):
        notification = Notification(
            user_id=self.current_user.sub, title=title, message=message, read=False
        )
        if payload:
            notification.payload = payload

        self.session.add(notification)
        self.session.commit()
        self.session.refresh(notification)

        notification_dict: dict = notification.model_dump()

        await user_queues[notification.user_id].put(notification_dict)
        print("notification dic after added to nottification_queue", notification_dict)

        return notification

    async def get_notifications(self):
        statement = select(Notification).where(
            Notification.user_id == self.current_user.sub
        )
        notifications = self.session.exec(statement).all()
        return notifications

    async def mark_as_read(self, notification_id: str):
        statement = (
            select(Notification)
            .where(Notification.user_id == self.current_user.sub)
            .where(Notification.id == notification_id)
        )
        result = self.session.exec(statement)
        notification = result.one_or_none()

        if not notification:
            raise ValueError("Notification not found")

        notification.read = True
        self.session.add(notification)
        self.session.commit()
        self.session.refresh(notification)

        return notification

    async def mark_all_as_read(self):
        statement = (
            select(Notification)
            .where(Notification.user_id == self.current_user.sub)
            .where(col(Notification.read).is_(False))
        )
        results = self.session.exec(statement).all()

        for notif in results:
            notif.read = True
            self.session.add(notif)

        self.session.commit()

        return {"status": "success", "message": "All notifications marked as read"}
