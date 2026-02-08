from motor.motor_asyncio import AsyncIOMotorClient
from app.db.config import settings
from app.bridge.logging_config import setup_logging

logger = setup_logging(__name__)

MONGO_URI = settings.MONGO_URI

client = AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client.get_default_database()
products_collection = db["products"]
outbox_collection = db["outbox"]

async def ping_mongo():
    try:
        await client.admin.command('ping')
        logger.info("Successfully connected to MongoDB.")
    except Exception as e:
        logger.error(f"MongoDB connection failed: {e}")
