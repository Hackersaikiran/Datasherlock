"""MongoDB client setup and accessors."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection

from app.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_client: AsyncIOMotorClient | None = None
_collection: AsyncIOMotorCollection | None = None


async def init_mongo() -> None:
    global _client, _collection
    if _client is not None:
        return

    try:
        _client = AsyncIOMotorClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
        database = _client[settings.mongodb_db_name]
        _collection = database["reports"]
        
        await _client.admin.command("ping")
        logger.info("MongoDB connection verified")
    except Exception as exc:
        logger.warning(f"MongoDB connection failed: {exc}. Running in read-only mode.")
        _client = None
        _collection = None


def get_reports_collection() -> AsyncIOMotorCollection:
    if _collection is None:
        logger.warning("MongoDB collection not available. Request will return mock data.")
        raise RuntimeError("MongoDB not initialized - check connection settings")
    return _collection


async def close_mongo() -> None:
    global _client, _collection
    if _client is not None:
        _client.close()
    _client = None
    _collection = None
