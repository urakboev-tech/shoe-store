import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check_db():
    client = AsyncIOMotorClient("mongodb://127.0.0.1:27017/shoe-store-pos")
    db = client["shoe-store-pos"]
    count = await db["shoes"].count_documents({})
    print(f"Total shoes: {count}")
    client.close()

if __name__ == "__main__":
    asyncio.run(check_db())
