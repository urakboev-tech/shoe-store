import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
from bson import ObjectId

MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"

async def patch_db():
    print("Connecting to DB to patch missing fields...")
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client["shoe-store-pos"]
    
    admin = await db["users"].find_one({"role": "owner"})
    admin_id = admin["_id"] if admin else ObjectId()
    now = datetime.utcnow()
    
    # Patch brands
    brands_res = await db["brands"].update_many(
        {"createdAt": {"$exists": False}},
        {"$set": {
            "createdBy": admin_id,
            "createdAt": now,
            "updatedAt": now
        }}
    )
    print(f"✅ Patched {brands_res.modified_count} brands with missing datetime/owner fields.")
    
    # Patch shoe types just in case
    types_res = await db["shoetypes"].update_many(
        {"createdAt": {"$exists": False}},
        {"$set": {
            "createdBy": admin_id,
            "createdAt": now,
            "updatedAt": now
        }}
    )
    print(f"✅ Patched {types_res.modified_count} shoe types with missing datetime/owner fields.")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(patch_db())
