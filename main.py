import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.router.router import router as recommendations_router
from app.core.database import connect_to_mongo, close_mongo_connection
from app.core.config import settings
from app.core.logger import setup_logging, logger
from app.core.middleware import LoggingMiddleware, ExceptionMiddleware

# Initialize Advanced Logging
setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle application startup and shutdown events.
    """
    logger.info("Starting up application...")
    await connect_to_mongo()
    yield
    await close_mongo_connection()
    logger.info("Shutting down application...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Professional API to query recommended instances from MongoDB",
    version="1.2.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Register Middleware (Note: Middleware is executed in reverse order of registration)
app.add_middleware(LoggingMiddleware)
app.add_middleware(ExceptionMiddleware)

# Include the consolidated router
app.include_router(recommendations_router)

if __name__ == "__main__":
    logger.info("Launching server...")
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True
    )
