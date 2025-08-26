from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from ..core.config import settings

_mongo_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None

async def get_database() -> AsyncIOMotorDatabase:
	global _mongo_client, _db
	if _db is None:
		_mongo_client = AsyncIOMotorClient(settings.mongodb_uri)
		_db = _mongo_client[settings.mongodb_db]
	return _db

async def close_database() -> None:
	global _mongo_client
	if _mongo_client is not None:
		_mongo_client.close()
		_mongo_client = None
