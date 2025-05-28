# exceptions.py

from fastapi import status
from typing import Optional, List, Any

class BaseAppException(Exception):
    def __init__(self, message: str, code: int = status.HTTP_400_BAD_REQUEST, errors: Optional[List[Any]] = None):
        self.message = message
        self.code = code
        self.errors = errors if errors is not None else []
        super().__init__(message)
