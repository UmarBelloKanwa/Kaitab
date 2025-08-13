from .models import Notification, connections
from ..auth.schemas import CurrentUser, UserCookies
from sqlmodel import Session, select, col


class NotificationService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    async def create_notification(
        self, message: str, payload: list[dict] | None = None
    ):
        notification = Notification(
            user_id=self.current_user.sub, message=message, read=False
        )
        if payload:
            notification.payload = payload

        self.session.add(notification)
        ws = connections.get(self.current_user.sub)
        if ws:
            import asyncio

            asyncio.create_task(
                ws.send_json({"event": "new_notification", "message": message})
            )

        self.session.refresh(notification)
        return notification

    async def get_notifications(self):
        statement = select(Notification).where(
            Notification.user_id == self.current_user.sub
        )
        notifications = self.session.exec(statement).all()
        if not notifications:
            raise ValueError("Notifications not founded")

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
