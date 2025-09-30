"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from ..config import get_settings
from .routers import data, pipeline, quality, health
from .middleware import RateLimitMiddleware, LoggingMiddleware
from .dependencies import get_current_user

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Universal Data Cleaning Pipeline API")
    
    # Initialize database connections, caches, etc.
    # await initialize_database()
    # await initialize_cache()
    
    yield
    
    # Shutdown
    logger.info("Shutting down Universal Data Cleaning Pipeline API")
    
    # Cleanup resources
    # await cleanup_database()
    # await cleanup_cache()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title="Universal Data Cleaning Pipeline API",
        description="A comprehensive API for automated data cleaning and quality assessment",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add custom middleware
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(LoggingMiddleware)
    
    # Include routers
    app.include_router(
        health.router,
        prefix="/api/v1",
        tags=["health"]
    )
    
    app.include_router(
        data.router,
        prefix="/api/v1/data",
        tags=["data"],
        dependencies=[Depends(get_current_user)]
    )
    
    app.include_router(
        pipeline.router,
        prefix="/api/v1/pipeline",
        tags=["pipeline"],
        dependencies=[Depends(get_current_user)]
    )
    
    app.include_router(
        quality.router,
        prefix="/api/v1/quality",
        tags=["quality"],
        dependencies=[Depends(get_current_user)]
    )
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        logger.error(f"Global exception: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An internal server error occurred",
                    "details": str(exc) if settings.debug else None
                }
            }
        )
    
    return app


# Create the application instance
app = create_app()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Universal Data Cleaning Pipeline API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "universal_cleaning_pipeline.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
