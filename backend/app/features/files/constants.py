from enum import Enum
from app.core.config import IS_RENDER

class Buckets(str, Enum):
    PRIVATE_ASSETS = (
        "feedple-private-assets"
        if not IS_RENDER else "private-assets"
    )
    PUBLIC_ASSETS = (
        "feedple-public-assets"
        if not IS_RENDER else "public-assets"
    )
    
