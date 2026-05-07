from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import AppException

class MongoDB:
    """
    MongoDB connection manager.
    """
    client: AsyncIOMotorClient = None
    database = None

db = MongoDB()

async def connect_to_mongo():
    """
    Establish a connection to MongoDB using the configured URL.
    """
    try:
        db.client = AsyncIOMotorClient(settings.MONGODB_URL)
        db.database = db.client[settings.DATABASE_NAME]
        await db.client.admin.command('ping')
        logger.info(f"Connected to MongoDB: {settings.DATABASE_NAME}")
    except Exception as e:
        logger.error(f"MongoDB connection failed: {str(e)}")
        raise AppException(
            message="Database connection error",
            status_code=503,
            error_type="DatabaseError",
            details={"error": str(e)}
        )

async def close_mongo_connection():
    """
    Close the MongoDB connection.
    """
    if db.client:
        db.client.close()
        logger.info("MongoDB connection closed")
