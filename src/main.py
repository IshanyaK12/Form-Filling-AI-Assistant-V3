"""Main entry point for AI-Powered Form Filling Assistant."""
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import auth, documents, forms
from src.utils.config import Settings
from src.utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown."""

    logger.info("Starting AI-Powered Form Filling Assistant")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    yield

    logger.info("Shutting down AI-Powered Form Filling Assistant")


app = FastAPI(
    title="AI-Powered Form Filling Assistant",
    description="Intelligent form filling assistant for Indian citizen services",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return JSONResponse(
        status_code=200,
        content={"status": "healthy", "service": "AI-Powered Form Filling Assistant"},
    )


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return JSONResponse(
        status_code=200,
        content={
            "service": "AI-Powered Form Filling Assistant for Indian Citizen Services",
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc",
        },
    )


app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(forms.router, prefix="/api/forms", tags=["Forms"])


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
