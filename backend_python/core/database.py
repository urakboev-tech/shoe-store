from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings

class Database:
    client: AsyncIOMotorClient = None
    db = None

db_instance = Database()

async def connect_to_mongo():
    db_instance.client = AsyncIOMotorClient(settings.MONGODB_URI)
    # Ma'lumotlar bazasi nomini Mongo URI dan yulib olamiz yoki odatiy nom qo'yamiz
    db_name = settings.MONGODB_URI.split("/")[-1].split("?")[0]
    if not db_name:
        db_name = "shoe-store-pos"
    db_instance.db = db_instance.client[db_name]
    print(f"Connected to MongoDB: {db_name}")

async def close_mongo_connection():
    if db_instance.client is not None:
        db_instance.client.close()
        print("MongoDB connection closed.")

def get_database():
    return db_instance.db
