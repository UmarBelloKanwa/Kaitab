from sqlmodel import SQLModel, create_engine
from .config import (
  DATABASE_URL, IS_DEVELOPMENT, UPSTASH_REDIS_REST_TOKEN, UPSTASH_REDIS_REST_URL,
  DATABASE, PASSWORD, CONN_NAME, USER
)
from sqlalchemy.pool import NullPool
from typing import Optional
from upstash_redis import Redis
from .config import UPSTASH_REDIS_REST_URL
from sqlalchemy.engine.url import URL

internalErr = ValueError("An internal error occured")

if DATABASE_URL is None:
    raise internalErr

def get_db_engine():
    """Initializes a SQLAlchemy engine using a Unix socket connection."""

    if not CONN_NAME:
        raise ValueError("CLOUD_SQL_CONNECTION_NAME is missing in environment.")
    
    # Construct the SQLAlchemy connection URL for a Unix socket
    db_url = URL.create(
        drivername="postgresql+pg8000",
        username=USER,
        password=PASSWORD,
        database=DATABASE,
        # The 'unix_sock' query parameter is used by pg8000
        query={
            "unix_sock": f"/cloudsql/{CONN_NAME}/.s.PGSQL.5432"
        },
    )
    
    # Create the engine, configure connection pooling as best practice
    engine = create_engine(
        db_url,
        pool_size=5,          # Max number of persistent connections
        max_overflow=2,       # Max number of temporary connections
        pool_timeout=30,      # Timeout in seconds before giving up on a connection
        pool_recycle=1800,    # Recycle connections after this many seconds
    )
    
    return engine

try:
    if (IS_DEVELOPMENT):
        engine = create_engine(DATABASE_URL, client_encoding="utf8", poolclass=NullPool)
    else:
        engine = get_db_engine()
except:
    print("Database Connection Error Occured!!!")


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def delete_db_tables():
    SQLModel.metadata.drop_all(engine)

redis = Redis(
    url=UPSTASH_REDIS_REST_URL,
    token=UPSTASH_REDIS_REST_TOKEN,
)
