from fastapi import APIRouter, Depends, WebSocket, HTTPException, status
from fastapi_utils.cbv import cbv
from typing import List
from .service import NotificationService
from .dependencies import get_db_session
from .models import connections
from .schemas import NotificationOut, NotificationReadResponse

notification_router = APIRouter()


@cbv(notification_router)
class NotificationRouter:
    service: NotificationService = Depends(get_db_session)

    # REST Endpoints
    @notification_router.get("/notifications", response_model=List[NotificationOut])
    async def get_notifications(self):
        # Get all notifications
        return await self.service.get_notifications()

    @notification_router.post(
        "/notifications/{notification_id}/read", response_model=NotificationReadResponse
    )
    async def mark_as_read(self, notification_id: str):
        # Mark a single notification as read.
        updated = await self.service.mark_as_read(notification_id)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
            )
        return {"success": True, "id": notification_id}

    @notification_router.post("/notifications/read-all")
    async def mark_all_as_read(self):
        # Mark all notifications as read
        await self.service.mark_all_as_read()
        return {"success": True}


# WebSocket route outside the CBV
@notification_router.websocket("/ws/notifications")
async def notifications_ws(
    websocket: WebSocket, service: NotificationService = Depends(get_db_session)
):
    user_id: str = service.current_user.sub

    await websocket.accept()
    connections[user_id] = websocket
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        connections.pop(user_id, None)
