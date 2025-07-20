from pydantic import BaseModel
from fastapi import UploadFile
from typing import Optional


class BookUploadData(BaseModel):
    file_name: str
    description: str
    title: str
    author: str
    file: UploadFile
    cover_photo: UploadFile
    main_photo: UploadFile
