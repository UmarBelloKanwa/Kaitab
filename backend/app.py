from contextlib import asynccontextmanager
from .auth.router import auth_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import create_db_and_tables, delete_db_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        #delete_db_tables()
        create_db_and_tables()
    except Exception as e:
        raise e
    yield


app = FastAPI(
    lifespan=lifespan,
    servers=[
        {"url":  "http://localhost:3000", "description": "Backend API"}
    ],
    root_path="/api/py"
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost",
]

app.add_middleware(
    CORSMiddleware, 
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["auth"])