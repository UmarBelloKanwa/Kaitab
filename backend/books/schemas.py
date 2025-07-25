from pydantic import BaseModel, Field, field_validator
from fastapi import UploadFile
import os


class BookUploadData(BaseModel):
    book_name: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=10, max_length=1000)
    author: str = Field(..., min_length=3, max_length=100)
    topic: str | int = Field(...)
    file: UploadFile = Field(...)
    cover_photo: UploadFile = Field(...)
    main_photo: UploadFile = Field(...)

    @field_validator("file")
    def validate_file(cls, upload_file: UploadFile) -> UploadFile:
        filename = upload_file.filename or ""
        ext = os.path.splitext(filename)[-1].lower()
        if ext != ".pdf":
            raise ValueError("Uploaded file must be a PDF (.pdf).")
        return upload_file

    @field_validator("cover_photo", "main_photo")
    def validate_images(cls, upload_file: UploadFile) -> UploadFile:
        filename = upload_file.filename or ""
        ext = os.path.splitext(filename)[-1].lower()
        if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
            raise ValueError("Image must be in jpg, jpeg, png, or webp format.")
        return upload_file
