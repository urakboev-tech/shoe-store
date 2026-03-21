import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from bson import ObjectId

MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"

async def add_shoe_types():
    print("Connecting to MongoDB Atlas...")
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client["shoe-store-pos"]
    
    admin = await db["users"].find_one({"role": "owner"})
    admin_id = admin["_id"] if admin else ObjectId()
    now = datetime.now(timezone.utc)
    
    # Get all brands
    brands = {}
    async for b in db["brands"].find({}):
        brands[b["name"]] = b["_id"]
    
    print(f"Found brands: {list(brands.keys())}")
    
    shoe_types = [
        {"name": "Sneakers", "genderCategory": "Unisex"},
        {"name": "Boots", "genderCategory": "Men"},
        {"name": "Sandals", "genderCategory": "Unisex"},
        {"name": "Loafers", "genderCategory": "Men"},
        {"name": "Running Shoes", "genderCategory": "Unisex"},
        {"name": "Casual", "genderCategory": "Unisex"},
        {"name": "Formal", "genderCategory": "Men"},
        {"name": "Sports", "genderCategory": "Unisex"},
    ]
    
    # Assign each type to the first available brand
    first_brand_id = list(brands.values())[0] if brands else ObjectId()
    
    added = 0
    for t in shoe_types:
        existing = await db["shoetypes"].find_one({"name": t["name"]})
        if not existing:
            doc = {
                "name": t["name"],
                "genderCategory": t["genderCategory"],
                "brandId": first_brand_id,
                "createdBy": admin_id,
                "createdAt": now,
                "updatedAt": now,
            }
            await db["shoetypes"].insert_one(doc)
            print(f"✅ Added type: {t['name']}")
            added += 1
        else:
            print(f"ℹ️ Type already exists: {t['name']}")
    
    print(f"\nDone! {added} new shoe types added.")
    client.close()

if __name__ == "__main__":
    asyncio.run(add_shoe_types())
