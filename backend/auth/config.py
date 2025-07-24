import os
from dotenv import load_dotenv

load_dotenv(".env")
load_dotenv(".env.backend")

ENV = os.getenv("APP_ENV", "development")
load_dotenv(f".env.{ENV}")

IS_PRODUCTION = ENV == "production"
ALGORITHM = str(os.getenv("ALGORITHM"))
JWT_REFRESH_SECRET_KEY = str(os.getenv("JWT_REFRESH_SECRET_KEY"))
JWT_SECRET_KEY = str(os.getenv("JWT_SECRET_KEY"))
