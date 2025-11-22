from sqlmodel import SQLModel, create_engine
from .config import DATABASE_URL, SUPABASE_KEY, SUPABASE_URL, IS_DEVELOPMENT, UPSTASH_REDIS_REST_TOKEN, UPSTASH_REDIS_REST_URL
from sqlalchemy.pool import NullPool
from supabase import Client, create_client
from typing import Optional
from upstash_redis import Redis
from .config import UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN

internalErr = ValueError("An internal error occured")

if DATABASE_URL is None:
    raise internalErr


try:
    engine = create_engine(DATABASE_URL, client_encoding="utf8", poolclass=NullPool)
except:
    print("Database Connection Error Occured!!!")

supabase: Optional[Client] = (
    create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None
)

if not IS_DEVELOPMENT and not supabase:
    raise internalErr


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def delete_db_tables():
    SQLModel.metadata.drop_all(engine)

redis = Redis(
    url=UPSTASH_REDIS_REST_URL,
    token=UPSTASH_REDIS_REST_TOKEN,
)