from google.cloud import storage
from sqlmodel import Session
from google.cloud.storage.blob import Blob
from typing import Optional
from ..auth.schemas import CurrentUser
from ..users.models import UserFile
from .constants import Buckets
from datetime import timedelta

class FileService:
    def __init__(self, session: Session, current_user: CurrentUser | None):
        self.session = session
        self.current_user = current_user
        self.client = storage.Client()
        self.public_bucket = self.client.bucket(Buckets.PUBLIC_ASSETS.value)
        self.private_bucket = self.client.bucket(Buckets.PRIVATE_ASSETS.value)

    async def upload_file_get_url(
        self,
        bucket_name: Buckets,
        path: str,
        file: bytes,
        file_options: dict = {"content-type": "auto"}
    ) -> str:
        
        bucket = (
            self.public_bucket
            if bucket_name == Buckets.PUBLIC_ASSETS
            else self.private_bucket
        )

        content_type = file_options.get("content-type", "application/octet-stream")
        allow_overwrite = file_options.get("upsert", "false") == "true"

        blob: Blob = bucket.blob(path)

        # Overwrite behavior
        if not allow_overwrite and blob.exists():
            raise Exception("File already exists and overwrite is disabled")

        # Upload
        blob.upload_from_string(file, content_type=content_type)

        url: Optional[str] = None

        # Only public bucket gets a permanent URL
        if bucket_name == Buckets.PUBLIC_ASSETS:
            url = blob.public_url

        # Save record to DB
        user_file = UserFile(
            bucket=bucket_name,
            user_public_id=self.current_user.sub,
            path=path,
        )
        self.session.add(user_file)
        self.session.flush()

        return url if url else path

    def get_file_url(self, bucket_name: Buckets, path: str, expires_in=3600) -> str:
        bucket = (
            self.public_bucket
            if bucket_name == Buckets.PUBLIC_ASSETS
            else self.private_bucket
        )

        blob = bucket.blob(path)

        # Public bucket → return public URL
        if bucket_name == Buckets.PUBLIC_ASSETS:
            blob.make_public()
            return blob.public_url

        # Private bucket → return signed URL
        if bucket_name == Buckets.PRIVATE_ASSETS:
            return blob.generate_signed_url(
                version="v4",
                expiration=timedelta(seconds=expires_in),
                method="GET",
            )