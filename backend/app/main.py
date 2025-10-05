from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_500_INTERNAL_SERVER_ERROR
from app.core.database import create_db_and_tables, delete_db_tables
from app.core.config import FRONTEND_URL, BACKEND_URL
from app.core.exceptions import BaseAppException
from app.features.auth.router import auth_router
from app.features.users.router import user_router
from app.features.books.router import book_router
from app.features.notifications.router import notification_router
from app.features.topics.seed_data import seed_categories_and_topics
from app.features.topics.router import topic_router
from app.features.users.seed_data import seed_user_professions
from app.features.books.scheduler import books_posts_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Set up DB
        # delete_db_tables()
        create_db_and_tables()
        seed_user_professions()
        seed_categories_and_topics()

        # Start the books posts scheduler
        # books_posts_scheduler.start()

        yield  # Control passes to FastAPI here (app runs)

    # except Exception as e:
    #     raise e

    finally:
        # Shutdown the scheduler when the app stops
        books_posts_scheduler.shutdown()
        print("Scheduler stopped")


app = FastAPI(
    lifespan=lifespan,
    servers=[{"url": BACKEND_URL, "description": "Backend API"}],
    root_path="/api/py",
)

origins = [
    "http://localhost:3000",  # Next.js dev server
    "http://127.0.0.1:3000",  # sometimes Next.js serves here
    BACKEND_URL,
    FRONTEND_URL,
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check():
    return JSONResponse(status_code=200, content={"status": "ok"})


# Custom error response structure
def error_response(code: int, message: str, errors: list = []):
    return JSONResponse(
        status_code=code,
        content={"error": {"code": code, "message": message, "errors": errors}},
    )


# Validation errors (Pydantic)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    error_details = exc.errors()

    if error_details:
        for error in error_details:
            loc = error.get("loc", [])
            msg = error.get("msg", "Invalid input")

            # Remove the "Value error, " prefix if present
            if msg.lower().startswith("value error, "):
                msg = msg[len("Value error, ") :].strip()

            # Strip "body" if it's part of the location path
            if loc and loc[0] == "body":
                loc = loc[1:]

            field_name = ".".join(str(part) for part in loc) if loc else "body"

            errors.append(
                {
                    "field": field_name if field_name != "body" else "body",
                    "message": msg,
                }
            )
    else:
        errors.append(
            {"field": "body", "message": "Request body is missing or invalid."}
        )

    return error_response(HTTP_400_BAD_REQUEST, "Validation failed", errors)


# Custom App Logic Errors
@app.exception_handler(BaseAppException)
async def base_app_exception_handler(request: Request, exc: BaseAppException):
    return JSONResponse(
        status_code=exc.code,
        content={
            "error": {"code": exc.code, "message": exc.message, "errors": exc.errors}
        },
    )


# HTTPException (manually raised in routes)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return error_response(exc.status_code, exc.detail)


# ValueError (Python built-in)
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return error_response(HTTP_400_BAD_REQUEST, str(exc))


# Catch-all (500 errors, unhandled exceptions)
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Optional: log the error here
    return error_response(
        HTTP_500_INTERNAL_SERVER_ERROR, "An unexpected error occurred."
    )


app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(user_router, prefix="/user", tags=["user", "profiles"])
app.include_router(topic_router, prefix="/topic", tags=["topic", "interest"])
app.include_router(book_router, prefix="/book", tags=["book", "pages"])
app.include_router(notification_router, prefix="/notification", tags=["notifications"])
