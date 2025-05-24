from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "postgresql://postgres:0101@localhost:5432/kaitabdb"
engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
   
def delete_db_tables():
    SQLModel.metadata.drop_all(engine)