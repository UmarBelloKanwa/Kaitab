from google.cloud import storage
from sqlmodel import Session
from google.cloud.storage.blob import Blob
from typing import Optional
from ..auth.schemas import CurrentUser
from ..users.models import UserFile
from .constants import Buckets
from datetime import timedelta
from app.core.config import IS_RENDER
from app.core.database import supabase

class FileService:
    def __init__(self, session: Session, current_user: CurrentUser | None):
        self.session = session
        self.current_user = current_user

        if IS_RENDER:
            # Supabase only (Render)
            self.public_bucket = supabase.storage.from_(Buckets.PUBLIC_ASSETS.value)
            self.private_bucket = supabase.storage.from_(Buckets.PRIVATE_ASSETS.value)
        else:
             # Google Cloud Storage only 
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
        
        if IS_RENDER:
            return await self.supabase_upload_file_get_url(
                bucket_name=bucket_name, path=path, 
                file=file, file_options=file_options
            )
        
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
        if self.current_user:
            user_file = UserFile(
                bucket=bucket_name,
                user_public_id=self.current_user.sub,
                path=path,
            )
            self.session.add(user_file)
            self.session.flush()

        return url if url else path

    def get_file_url(self, bucket_name: Buckets, path: str, expires_in=3600) -> str:

        if IS_RENDER:
            return self.supabase_get_file_url(
                bucket_name=bucket_name, path=path, expires_in=expires_in
            )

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
    
    async def supabase_upload_file_get_url(
        self,
        bucket_name: Buckets,
        path: str,
        file: bytes,
        file_options: dict ={"content-type": "auto"},
    ) -> str:
        # choose correct bucket
        bucket = (
            self.public_bucket
            if bucket_name == Buckets.PUBLIC_ASSETS
            else self.private_bucket
        )

        # Allow overwrite to file
        file_options.update({"upsert": "true"})

        # upload the file
        res = bucket.upload(path=path, file=file, file_options=file_options)
        if not res:
            raise Exception("Upload failed, please try again")

        url = None
        
        # For public bucket → return permanent public URL
        if bucket_name == Buckets.PUBLIC_ASSETS:
            url = bucket.get_public_url(path)
        
        if self.current_user:
            user_file = UserFile(
                bucket=bucket_name,
                user_public_id=self.current_user.sub,
                path=path,
            )
            
            self.session.add(user_file)
            self.session.flush()

        return url if url else path
    
    def supabase_get_file_url(self, bucket_name: Buckets, path: str, expires_in=3600) -> str: # Expires in 1 hour
        if bucket_name == Buckets.PUBLIC_ASSETS:
            return self.public_bucket.get_public_url(path)
        if bucket_name == Buckets.PRIVATE_ASSETS:
            return self.private_bucket.create_signed_url(path, expires_in).get("signedURL")