from enum import Enum
from pydantic import Field

class VisibilityType(str, Enum):
    PUBLIC = "public"
    FOLLOWERS = "followers"
    PRIVATE = "private"
