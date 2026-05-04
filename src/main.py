import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.api.router import api_router
from src.core.database import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB on startup
    logger.info("Initializing database...")
    await init_db()
    yield
    logger.info("Shutting down...")

app = FastAPI(
    title="Valura AI Agent Ecosystem",
    description="Intelligence layer for novice investors",
    version="1.0.0",
    lifespan=lifespan
)

# Include our chat/pipeline router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Valura AI Agent Ecosystem",
        "endpoints": {
            "health": "/health",
            "chat": "/api/v1/chat"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
