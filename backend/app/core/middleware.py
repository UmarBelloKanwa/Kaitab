from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_500_INTERNAL_SERVER_ERROR
from app.core.config import FRONTEND_URL, BACKEND_URL
from app.core.exceptions import BaseAppException
from .auth import AuthMiddleware

def setup_cors(app: FastAPI):
    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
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

def error_response(code: int, message: str, errors: list = []):
    return JSONResponse(
        status_code=code,
        content={"error": {"code": code, "message": message, "errors": errors}},
    )

def setup_exception_handlers(app: FastAPI):
    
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

    app.add_middleware(AuthMiddleware)