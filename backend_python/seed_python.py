import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime

# DB Connection directly
MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"
client = AsyncIOMotorClient(MONGODB_URI)
db = client["shoe-store-pos"]

import bcrypt
from datetime import datetime

# DB Connection directly
MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"
client = AsyncIOMotorClient(MONGODB_URI)
db = client["shoe-store-pos"]

async def seed_data():
    print("Seeding database with Demo Users...")
    
    # Check if users already exist
    existing_owner = await db["users"].find_one({"email": "owner@shoestore.com"})
    if existing_owner:
        print("Owner already exists. Dropping users collection to start fresh...")
        await db["users"].drop()
        
    # Hashing with bcrypt directly to avoid passlib bugs
    owner_pwd = bcrypt.hashpw("Owner@123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    staff_pwd = bcrypt.hashpw("Staff@123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    users = [
        {
            "name": "Admin Owner",
            "email": "owner@shoestore.com",
            "role": "owner",
            "avatar": "https://icon-library.com/images/anonymous-avatar-icon/anonymous-avatar-icon-25.jpg",
            "hashed_password": owner_pwd,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "name": "Sales Staff",
            "email": "staff@shoestore.com",
            "role": "user",
            "avatar": "https://icon-library.com/images/anonymous-avatar-icon/anonymous-avatar-icon-25.jpg",
            "hashed_password": staff_pwd,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
    ]
    
    await db["users"].insert_many(users)
    print("✅ Created Owner: owner@shoestore.com | Pass: Owner@123")
    print("✅ Created Staff: staff@shoestore.com | Pass: Staff@123")
    
    print("\nSeeding completed successfully!")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_data())
