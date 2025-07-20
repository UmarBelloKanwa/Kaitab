import os
from dotenv import load_dotenv

# Load base .env
load_dotenv(".env", override=False)

# Load environment-specific overrides, e.g., .env.development
ENV = os.getenv("APP_ENV", "development")

load_dotenv(f".env.{ENV}", override=False)

# Extract DB connection components
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
DATABASE = os.getenv("DB_DATABASE")
USER = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")

IS_DEVELOPMENT = ENV == "development"

# Construct full DATABASE_URL
DATABASE_URL = f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
