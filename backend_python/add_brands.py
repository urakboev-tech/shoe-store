import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"

async def add_custom_brands():
    print("Connecting to MongoDB Atlas...")
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client["shoe-store-pos"]
    
    new_brands = [
        {"name": "Umma", "description": "Local premium brand", "logo": ""},
        {"name": "Viqor", "description": "Local premium brand", "logo": ""},
        {"name": "Saber", "description": "Local premium brand", "logo": ""}
    ]
    
    added_count = 0
    for brand in new_brands:
        existing = await db["brands"].find_one({"name": brand["name"]})
        if not existing:
            await db["brands"].insert_one(brand)
            print(f"✅ Added brand: {brand['name']}")
            added_count += 1
        else:
            print(f"ℹ️ Brand already exists: {brand['name']}")
            
    print(f"\nCompleted! {added_count} new brands were added.")
    client.close()
    
if __name__ == "__main__":
    asyncio.run(add_custom_brands())
