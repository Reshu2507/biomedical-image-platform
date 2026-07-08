from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.api import api_router
from app.db.base_class import Base
from app.db.session import engine

# Automatically create PostgreSQL tables if they do not exist
# In production, alembic migrations would manage this lifecycle.
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Warning: Database tables could not be created automatically: {str(e)}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Quantitative Biomedical Image Analysis & Model Training Platform",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set CORS origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin).strip("/") for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include core endpoints
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    """
    Standardizes unhandled exception JSON responses.
    """
    return JSONResponse(
        status_code=500,
        content={"detail": f"An internal server error occurred: {str(exc)}"}
    )

@app.get("/")
def read_root():
    return {
        "status": "online",
        "platform": settings.PROJECT_NAME,
        "version": "1.0.0",
        "author": "Reshma"
    }
