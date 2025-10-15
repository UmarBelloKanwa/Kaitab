from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    WebSocket,
)
from fastapi_utils.cbv import cbv
from typing import List
from .service import NotificationService
from .dependencies import get_db_session, get_ws_db_session
from .schemas import NotificationRead, NotificationReadResponse
from app.core.auth import get_user

notification_router = APIRouter()


@cbv(notification_router)
class NotificationRouter:
    service: NotificationService = Depends(get_db_session)

    # REST Endpoints
    @notification_router.get(
        "/user-notifications", response_model=List[NotificationRead]
    )
    async def get_notifications(self, user=Depends(get_user)):
        # Get all notifications
        return await self.service.get_notifications()

    @notification_router.post(
        "/read/{notification_id}", response_model=NotificationReadResponse
    )
    async def mark_as_read(self, notification_id: str, user=Depends(get_user)):
        # Mark a single notification as read.
        updated = await self.service.mark_as_read(notification_id)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
            )
        return {"success": True, "id": notification_id}

    @notification_router.post("/read-all")
    async def mark_all_as_read(self, user=Depends(get_user)):
        # Mark all notifications as read
        await self.service.mark_all_as_read()
        return {"success": True}


@notification_router.websocket("/ws/notifications")
async def websocket_endpoint(
    websocket: WebSocket, service: NotificationService = Depends(get_ws_db_session)
):
    # await websocket.accept()
    # await websocket.send_text("Connected OK")
    # await websocket.close()
    await service.notification_socket(websocket)
    
