# core/settings.py

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MAIL_USERNAME: str
    MAIL_FROM: str
    MAIL_PASSWORD: str
    MAIL_PORT: int
    MAIL_SERVER: str

    class Config:
        env_file = ".env"    # This tells Python to load variables from .env

settings = Settings()
