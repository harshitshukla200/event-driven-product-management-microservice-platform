from motor.motor_asyncio import AsyncIOMotorClient
from ..config import settings

MONGO_URI = settings.MONGO_URI
client = AsyncIOMotorClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client.get_default_database()
outbox_collection = db["outbox"]

async def ping_mongo():
    try:
        await client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(e)
