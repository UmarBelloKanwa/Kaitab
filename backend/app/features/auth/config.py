import os
from dotenv import load_dotenv

load_dotenv(".env")

ENV = os.getenv("APP_ENV", "development")

IS_PRODUCTION = ENV == "production"
ALGORITHM = str(os.getenv("ALGORITHM"))
JWT_REFRESH_SECRET_KEY = str(os.getenv("JWT_REFRESH_SECRET_KEY"))
JWT_SECRET_KEY = str(os.getenv("JWT_SECRET_KEY"))
