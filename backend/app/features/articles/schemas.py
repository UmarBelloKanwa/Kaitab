from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Union, Dict
from uuid import UUID
from datetime import datetime


class Article(BaseModel):
  title: str = Field(min_length=3)
  subtitle: Optional[str] = Field(default=None, max_length=300)
  content: Dict 