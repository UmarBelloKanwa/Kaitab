import os
from dotenv import load_dotenv

# Load base .env
load_dotenv(".env")

# Load environment-specific overrides, e.g., .env.development
ENV = os.getenv("APP_ENV", "development")

# Extract DB connection components
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
DATABASE = os.getenv("DB_DATABASE")
USER = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")

IS_DEVELOPMENT = ENV == "development"
IS_PRODUCTION = ENV == "production"

if (IS_DEVELOPMENT):
  HOST = os.getenv("LOCAL_CLOUD_SQL_HOST", "127.0.0.1")
else:
  PASSWORD = os.getenv("CLOUD_SQL_PASSWORD_ENC")

# Construct full DATABASE_URL
DATABASE_URL = f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

UPSTASH_REDIS_REST_URL = os.getenv("UPSTASH_REDIS_REST_URL") 
UPSTASH_REDIS_REST_TOKEN = os.getenv("UPSTASH_REDIS_REST_TOKEN")

ALGORITHM = str(os.getenv("ALGORITHM"))
JWT_REFRESH_SECRET_KEY = str(os.getenv("JWT_REFRESH_SECRET_KEY"))
JWT_SECRET_KEY = str(os.getenv("JWT_SECRET_KEY"))
