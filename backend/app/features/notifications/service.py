from fastapi import WebSocket, WebSocketDisconnect
from .models import Notification, active_connections
from ..auth.schemas import CurrentUser, UserCookies
from sqlmodel import Session, select, col
from .schemas import WSNotificationMsg
from .constants import NotificationAction
from fastapi.encoders import jsonable_encoder
import uuid


class NotificationService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    async def notification_socket(self, websocket: WebSocket):
        user_public_id: uuid.UUID = self.current_user.sub

        await websocket.accept()
        active_connections[user_public_id] = websocket

        try:
            while True:
                message: dict = await websocket.receive_json()
                msg: WSNotificationMsg = WSNotificationMsg(**message)

                if msg.data:
                    if msg.action == NotificationAction.MARK_READ:
                        await self.mark_as_read(msg.data.id)

                    elif msg.action == NotificationAction.DELETE:
                        await self.delete_notification(msg.data.id)

                elif msg.action == NotificationAction.MARK_ALL_AS_READ:
                    await self.mark_all_as_read()

                elif msg.action == NotificationAction.DELETE_ALL:
                    await self.delete_all_notifications()

        except WebSocketDisconnect:
            active_connections.pop(user_public_id, None)

    # Independent, send Notification call outside
    async def create_notification(
        self,
        title: str,
        message: str,
        payload: list[dict] | None = None,
        user_public_id: uuid.UUID | None = None,
    ):
        user_public_id = user_public_id or self.current_user.sub
        notification = Notification(
            user_public_id=user_public_id, title=title, message=message, read=False
        )
        if payload:
            notification.payload = payload

        self.session.add(notification)
        self.session.commit()
        self.session.refresh(notification)

        notification_dict: dict = notification.model_dump()
        websocket = active_connections.get(self.current_user.sub)
        if websocket:
            try:
                safe_notification = jsonable_encoder(
                    notification_dict
                )  # converts datetime → str
                await websocket.send_json(safe_notification)
            except Exception as e:
                print(f"Error sending notification: {e}")

        print("notification dic after added to nottification_queue", notification_dict)
        return notification

    # CRUD, unindependent, call by websocket
    async def get_notifications(self):
        statement = select(Notification).where(
            Notification.user_public_id == self.current_user.sub
        )
        notifications = self.session.exec(statement).all()
        return notifications

    async def mark_as_read(self, notification_id: str):
        statement = (
            select(Notification)
            .where(Notification.user_public_id == self.current_user.sub)
            .where(Notification.id == notification_id)
        )
        result = self.session.exec(statement)
        notification = result.one_or_none()

        if not notification:
            return

        notification.read = True
        self.session.add(notification)
        self.session.commit()
        self.session.refresh(notification)

        return notification

    async def mark_all_as_read(self):
        statement = (
            select(Notification)
            .where(Notification.user_public_id == self.current_user.sub)
            .where(col(Notification.read).is_(False))
        )
        results = self.session.exec(statement).all()

        for notif in results:
            notif.read = True
            self.session.add(notif)

        self.session.commit()

        return {"status": "success", "message": "All notifications marked as read"}

    async def delete_notification(self, notification_id: str):
        statement = (
            select(Notification)
            .where(Notification.user_public_id == self.current_user.sub)
            .where(Notification.id == notification_id)
        )
        result = self.session.exec(statement)
        notification = result.one_or_none()

        if not notification:
            return

        self.session.delete(notification)
        self.session.commit()

        return {"status": "success", "message": "Notification deleted"}

    async def delete_all_notifications(self):
        statement = select(Notification).where(
            Notification.user_public_id == self.current_user.sub
        )
        results = self.session.exec(statement).all()

        if not results:
            return {"status": "success", "message": "No notifications to delete"}

        for notif in results:
            self.session.delete(notif)

        self.session.commit()

        return {"status": "success", "message": "All notifications deleted"}
