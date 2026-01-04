import os
from token import NAME
from dotenv import load_dotenv

# Load base .env
load_dotenv(".env")

# Load environment-specific overrides, e.g., .env.development
ENV = os.getenv("APP_ENV", "development")
IS_DEVELOPMENT = ENV == "development"
IS_PRODUCTION = ENV == "production"
IS_RENDER = os.getenv("IS_RENDER", "False") == "True"
IS_LOCAL=os.getenv("IS_LOCAL", "False") == "True"

# Load Google Cloud SQL variables by default
HOST = os.getenv("GCLOUD_DB_HOST")
PORT = os.getenv("GCLOUD_DB_PORT")
DATABASE = os.getenv("GCLOUD_DB_NAME")
USER = os.getenv("GCLOUD_DB_USER")
PASSWORD = os.getenv("GCLOUD_DB_PASSWORD")
CONN_NAME = os.getenv("CLOUD_SQL_CONNECTION_NAME")  # instance connection name

EMAIL_API_URL = os.getenv("EMAIL_API_URL")

if IS_RENDER:
    PORT = os.getenv("SUPABASE_DB_PORT")
    DATABASE = os.getenv("SUPABASE_DB_NAME")
    HOST = os.getenv("SUPABASE_DB_HOST")
    USER = os.getenv("SUPABASE_DB_USER")
    PASSWORD = os.getenv("SUPABASE_DB_PASSWORD")

if IS_DEVELOPMENT:
    if not IS_RENDER: # because for render development, I used supabase
        # Local development settings of Google Cloud SQL 
        HOST = os.getenv("LOCAL_DB_HOST", "127.0.0.1")
    if IS_LOCAL:
        HOST = os.getenv("LOCAL_DB_HOST", "127.0.0.1")
        PORT = os.getenv("LOCAL_DB_PORT")
        PASSWORD = os.getenv("LOCAL_DB_PASSWORD")
        USER = os.getenv("LOCAL_DB_USER")
        NAME = os.getenv("LOCAL_DB_NAME")
    if IS_RENDER:
        EMAIL_API_URL = os.getenv("LOCAL_EMAIL_API_URL")


DATABASE_URL = f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

UPSTASH_REDIS_REST_URL = os.getenv("UPSTASH_REDIS_REST_URL") 
UPSTASH_REDIS_REST_TOKEN = os.getenv("UPSTASH_REDIS_REST_TOKEN")

ALGORITHM = str(os.getenv("ALGORITHM"))
JWT_REFRESH_SECRET_KEY = str(os.getenv("JWT_REFRESH_SECRET_KEY"))
JWT_SECRET_KEY = str(os.getenv("JWT_SECRET_KEY"))


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_SERVICE_ROLE = os.getenv("SUPABASE_SERVICE_ROLE")

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")
