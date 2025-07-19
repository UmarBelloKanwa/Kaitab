from sqlmodel import SQLModel, create_engine
from .config import DATABASE_URL
from sqlalchemy.pool import NullPool

if DATABASE_URL is None:
    raise ValueError("DATABASE_URL must be set and not None")

engine = create_engine(DATABASE_URL, client_encoding="utf8", poolclass=NullPool)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def delete_db_tables():
    SQLModel.metadata.drop_all(engine)
