"""
Main application entry point.

Initializes the FastAPI application, registers global middlewares (CORS),
includes API route endpoints, and starts the development server if run directly.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router
from app.config import settings
from app.utils.logger import logger

# Initialize logging before FastAPI startup
logger.info("Initializing FastAPI application...")

app = FastAPI(
    title="AI Dental Clinical Note Generator",
    description="Enterprise-ready backend service for processing dentist-patient encounter transcripts into SOAP clinical notes.",
    version="1.0.0",
)

# Set up CORS middleware for cross-origin web client integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the core API routes
app.include_router(api_router, tags=["dental-note-generator"])


@app.on_event("startup")
async def startup_event() -> None:
    """
    Life-cycle hook running on application startup.
    """
    logger.info("Application starting up in environment: %s", settings.APP_ENV)
    logger.info("Listening on host: %s, port: %d", settings.HOST, settings.PORT)


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """
    Life-cycle hook running on application shutdown.
    """
    logger.info("Application shutting down...")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.APP_ENV == "development",
    )
