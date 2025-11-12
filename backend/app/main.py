from fastapi import FastAPI
from app.core.lifespan import lifespan
from app.core.middleware import setup_cors, setup_exception_handlers
from app.api.router import api_router
from app.core.config import BACKEND_URL

app = FastAPI(
    lifespan=lifespan,
    servers=[{"url": BACKEND_URL, "description": "Feedple API"}],
    root_path="/api/py",
)

setup_cors(app)
setup_exception_handlers(app)  # Handlers


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}


app.include_router(api_router)
