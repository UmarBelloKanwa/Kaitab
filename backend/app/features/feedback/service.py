from fastapi import UploadFile
from sqlmodel import Session
from app.features.auth.schemas import CurrentUser, UserCookies
from .constant import FeedbackType, FeedbackStatus
from typing import Optional
from .models import Feedback
from ..files.service import FileService
from ..files.constants import Buckets
from uuid import uuid4
from ..mail.service import MailService
from ..users.service import UserService
from fastapi_mail import MessageType
from app.core.settings import settings
import json


class FeedbackService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    async def upload(self, file_service: FileService, file: UploadFile, folder="articles") -> str:
        # Generate unique filename
        ext = file.filename.split(".")[-1]
        file_path = f"{folder}/{uuid4()}.{ext}"

        # Read file bytes
        data = await file.read()

        # Upload 
        public_url = await file_service.upload_file_get_url(
            path = file_path,
            file=data,
            bucket_name= Buckets.PUBLIC_ASSETS
        )

        if not public_url:  # you can check `result.get('error')` in old SDKs
            raise Exception("Failed to upload file to Supabase")

        # Get public URL
        return public_url
    
    async def create_feedback(
        self,
        message: str,
        feedback_type: FeedbackType,
        image: Optional[UploadFile] = None,
    ) -> Feedback:

        # Determine user
        user_id = self.current_user.sub if self.current_user else None
        user_name = "Anonymous"
        user_role = "N/A"

        if user_id:
            user_service = UserService(
                cookies=self.cookies,
                current_user=self.current_user,
                db_session=self.session
            )
            user = await user_service.get_user_profile()
            user_name = user.full_name or "Unknown"
            user_role = "author" if user.is_author else "user"

        # Handle image upload
        image_url = None
        if image:
            file_service = FileService(
                session=self.session,
                current_user=self.current_user
            )
            image_url = await self.upload(
                file_service=file_service,
                file=image,
                folder="feedback"
            )

        # Create Feedback object
        feedback = Feedback(
            message=message,
            image_url=image_url,
            type=feedback_type,
            user_public_id=user_id
        )

        # Persist to DB
        self.session.add(feedback)
        self.session.commit()
        self.session.refresh(feedback)

        # repare image HTML if exists
        image_html = f'<img src="{image_url}" alt="Feedback image" />' if image_url else ""

        # Send notification email asynchronously
        title = (
            "Feature Request"
            if feedback_type == FeedbackType.FEATURE
            else "Bug Report"
        )
        subject = f"Feedple {title} from {user_id or 'Anonymous'}"
        
        await MailService.send(
            recipients=[settings.SUPPORT_EMAIL, settings.COMPANY_GMAIL],  # central inbox
            subject=subject,
            message_type=MessageType.html,  # MessageType.html if imported
            body=f"""
                <p>{feedback.message}</p>
                {image_html}
                <p>User ID: {feedback.user_public_id}</p>
                <p><strong>User Name:</strong> {user_name}</p>
                <p><strong>Role:</strong> {user_role}</p>
                <p>Submitted at: {feedback.created_at}</p>
            """
        )

        return feedback
