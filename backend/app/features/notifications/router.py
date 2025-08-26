from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.responses import StreamingResponse
from fastapi_utils.cbv import cbv
from typing import List
from .service import NotificationService
from .dependencies import get_db_session
from .schemas import NotificationRead, NotificationReadResponse

notification_router = APIRouter()


@cbv(notification_router)
class NotificationRouter:
    service: NotificationService = Depends(get_db_session)

    @notification_router.get("/stream")
    async def notifications_ws(self, request: Request):
        print("Stream notification come")
        # user_id = self.service.current_user.sub

        # async def event_generator():
        #     while True:
        #         if await request.is_disconnected():
        #             break

        #         data = await notification_queue.get()
        #         if data["user_id"] == user_id:  # Send only user-specific notifications
        #             yield f"{json.dumps(data)}\n\n"

        return StreamingResponse(
            self.service.stream_notification(request),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Transfer-Encoding": "chunked",
            },
        )

    # REST Endpoints
    @notification_router.get(
        "/user-notifications", response_model=List[NotificationRead]
    )
    async def get_notifications(self):
        # Get all notifications
        return await self.service.get_notifications()

    @notification_router.post(
        "/read/{notification_id}", response_model=NotificationReadResponse
    )
    async def mark_as_read(self, notification_id: str):
        # Mark a single notification as read.
        updated = await self.service.mark_as_read(notification_id)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
            )
        return {"success": True, "id": notification_id}

    @notification_router.post("/read-all")
    async def mark_all_as_read(self):
        # Mark all notifications as read
        await self.service.mark_all_as_read()
        return {"success": True}
