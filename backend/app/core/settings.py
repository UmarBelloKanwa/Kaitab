# core/settings.py

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MAIL_USERNAME: str
    MAIL_FROM: str
    MAIL_PASSWORD: str
    MAIL_PORT: int
    MAIL_SERVER: str
    SUPPORT_EMAIL: str
    COMPANY_GMAIL: str

    model_config = {
        "env_file": ".env",
        "extra": "ignore"
    }

settings = Settings()
