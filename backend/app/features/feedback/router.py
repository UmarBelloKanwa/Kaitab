from fastapi import APIRouter, Depends, Form, UploadFile, File
from fastapi_utils.cbv import cbv
from .service import FeedbackService
from .dependencies import get_db_session
from typing import Optional
from .constant import FeedbackType

feedback_router = APIRouter()


@cbv(feedback_router)
class FeedbackController:
    service: FeedbackService = Depends(get_db_session)

    @feedback_router.post("/submit")
    async def submit_feedback(
       self,
       feedback_type: FeedbackType = Form(FeedbackType.FEEDBACK, alias="feedbackType"),
       message: str = Form(...),
       image: Optional[UploadFile] = File(default=None)
    ):
        feedback = await self.service.create_feedback(
          message=message,
          feedback_type=feedback_type,
          image=image,
        )
        return {
          "success": True,
          "message": "Thanks for your feedback",
          "data": {
              "id": feedback.id,
              "status": feedback.status,
              "type": feedback.type,
          },
      }