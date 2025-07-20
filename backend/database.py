from sqlmodel import SQLModel, create_engine
from .config import DATABASE_URL, SUPABASE_KEY, SUPABASE_URL, IS_DEVELOPMENT
from sqlalchemy.pool import NullPool
from supabase import Client, create_client
from typing import Optional

internalErr = ValueError("An internal error occured")

if DATABASE_URL is None:
    raise internalErr

engine = create_engine(DATABASE_URL, client_encoding="utf8", poolclass=NullPool)

supabase: Optional[Client] = (
    create_client(SUPABASE_URL, SUPABASE_KEY)
    if not IS_DEVELOPMENT and SUPABASE_URL and SUPABASE_KEY
    else None
)

if not IS_DEVELOPMENT and not supabase:
    raise internalErr


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def delete_db_tables():
    SQLModel.metadata.drop_all(engine)
