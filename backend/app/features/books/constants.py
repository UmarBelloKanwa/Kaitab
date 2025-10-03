import enum

RESERVED_SLUGS = {
    "auth",
    "public",
    "admin",
    "api",
    "log-in",
    "sign-up",
    "reset-password",
    "publish",
    "profile",
    "settings",
    "dashboard",
    "user-info",
    "user-topics",
    "/",
    "/about",
    "/contact-us",
    "/privacy-policy",
    "/terms-of-service",
}


class ReactionType(str, enum.Enum):
    LIKE = "like"
    LOVE = "love"
    INSIGHTFUL = "insightful"
    CONFUSED = "confused"


class VisibilityType(str, enum.Enum):
    PUBLIC = "public"
    FOLLOWERS = "followers"
    PRIVATE = "private"
