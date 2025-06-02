from sqlmodel import SQLModel, create_engine
from .config import DATABASE_URL

if DATABASE_URL is None:
    raise ValueError("DATABASE_URL must be set and not None")

engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
   
def delete_db_tables():
    SQLModel.metadata.drop_all(engine)