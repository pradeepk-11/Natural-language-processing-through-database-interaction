"""Application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from src.config import settings
from src.api import routes

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.api_log_level.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="NLP Through Database Interaction",
    description="Convert natural language queries into MongoDB operations",
    version="0.1.0",
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(routes.router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("Starting NLP Database Interaction API")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"MongoDB: {settings.mongodb_url}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("Shutting down NLP Database Interaction API")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "NLP Through Database Interaction API",
        "version": "0.1.0",
        "status": "running"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.api_log_level
    )
