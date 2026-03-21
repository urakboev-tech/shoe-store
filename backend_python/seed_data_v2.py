import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
import random
from bson import ObjectId

MONGODB_URI = "mongodb+srv://admin:Mongo728867@shoe-store-cluster.cv5yoz8.mongodb.net/shoe-store-pos?retryWrites=true&w=majority&appName=shoe-store-cluster"
client = AsyncIOMotorClient(MONGODB_URI)
db = client["shoe-store-pos"]

async def seed_v2():
    print("🌱 Starting Comprehensive Seed (v2.1)...")
    
    # 1. Clear existing collections
    collections_to_drop = ["brands", "shoetypes", "shoes", "customers", "sales", "newarrivals"]
    for col in collections_to_drop:
        await db[col].drop()
    
    # Get the owner user to attach as creator
    owner = await db["users"].find_one({"role": "owner"})
    if not owner:
        print("❌ Error: Owner not found. Run seed_python.py first!")
        return
    
    owner_id = owner["_id"]

    # 2. Create Brands
    brands_data = [
        {"name": "Nike", "description": "Just Do It", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Adidas", "description": "Impossible is nothing", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Puma", "description": "Forever Faster", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Reebok", "description": "Be More Human", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "New Balance", "description": "Fearlessly Independent", "createdBy": owner_id, "createdAt": datetime.utcnow()}
    ]
    brand_results = await db["brands"].insert_many(brands_data)
    brand_ids = brand_results.inserted_ids

    # 3. Create Shoe Types
    types_data = [
        {"name": "Running", "brandId": brand_ids[0], "genderCategory": "Unisex", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Basketball", "brandId": brand_ids[0], "genderCategory": "Men", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Casual", "brandId": brand_ids[1], "genderCategory": "Women", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Lifestyle", "brandId": brand_ids[2], "genderCategory": "Unisex", "createdBy": owner_id, "createdAt": datetime.utcnow()},
        {"name": "Training", "brandId": brand_ids[3], "genderCategory": "Men", "createdBy": owner_id, "createdAt": datetime.utcnow()}
    ]
    type_results = await db["shoetypes"].insert_many(types_data)
    type_ids = type_results.inserted_ids

    # 4. Create 10 Detailed Shoes
    products = [
        ("Nike Pegasus 40", brand_ids[0], type_ids[0], "Mesh", 1400000, 1250000, "https://images.unsplash.com/photo-1542291026-7eec264c27ff", "Nike Official Store"),
        ("Adidas Ultraboost", brand_ids[1], type_ids[0], "Primeknit", 1800000, 1600000, "https://images.unsplash.com/photo-1587563871167-1ee9c731aefb", "Global Footwear Dist."),
        ("Nike LeBron 20", brand_ids[0], type_ids[1], "Synthetic", 2000000, 1900000, "https://images.unsplash.com/photo-1549298916-b41d501d3772", "Elite Sports Wholesale"),
        ("Puma RS-X", brand_ids[2], type_ids[3], "Suede/Mesh", 1100000, 950000, "https://images.unsplash.com/photo-1584735175315-9d5df23860e6", "Puma Regional Dist."),
        ("Adidas Stan Smith", brand_ids[1], type_ids[2], "Leather", 1000000, 850000, "https://images.unsplash.com/photo-1585232004423-244e0e6904e3", "Adidas Lifestyle"),
        ("Reebok Nano X3", brand_ids[3], type_ids[4], "Flexweave", 1300000, 1100000, "https://images.unsplash.com/photo-1539185441755-769473a23570", "Fitness Gear Inc."),
        ("New Balance 574", brand_ids[4], type_ids[3], "Suede", 900000, 800000, "https://images.unsplash.com/photo-1539185441755-769473a23570", "NB Authorized Dealer"),
        ("Nike Air Force 1", brand_ids[0], type_ids[3], "Leather", 1200000, 1100000, "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a", "Nike Heritage Store"),
        ("Puma Cali", brand_ids[2], type_ids[2], "Leather", 950000, 820000, "https://images.unsplash.com/photo-1608231387042-66d1773070a5", "Global Footwear Dist."),
        ("Adidas Forum Low", brand_ids[1], type_ids[3], "Leather", 1100000, 980000, "https://images.unsplash.com/photo-1518002171953-a080ee817e1f", "Elite Sports Wholesale"),
    ]

    shoes_data = []
    for name, b_id, t_id, material, mrp, price, img, source in products:
        variants = []
        sizes = [38, 39, 40, 41, 42, 43, 44, 45] # Central Asian Standard
        for size in sizes:
            qty = random.randint(0, 20)
            color = random.choice(["White", "Black", "Navy", "Red", "Grey"])
            sku = f"{name[:3].upper()}-{size}-{color[:2].upper()}"
            variants.append({"size": str(size), "color": color, "quantity": qty, "sku": sku})
        
        shoes_data.append({
            "name": name, "brandId": b_id, "typeId": t_id, "material": material,
            "mrp": mrp, "sellingPrice": price, "images": [img], "variants": variants,
            "source": source, "createdBy": owner_id, "createdAt": datetime.utcnow()
        })
    
    shoe_results = await db["shoes"].insert_many(shoes_data)
    shoe_ids = shoe_results.inserted_ids

    # 5. Create Customers
    customers_data = [
        {"name": "Ali Valiyev", "phone": "998901234567", "email": "ali@mail.uz", "loyaltyPoints": 150, "totalPurchases": 3, "createdBy": owner_id},
        {"name": "Anvar Karimov", "phone": "998912345678", "email": "anvar@mail.uz", "loyaltyPoints": 500, "totalPurchases": 12, "createdBy": owner_id},
        {"name": "Zuhra Akromova", "phone": "998933334455", "email": "zuhra@mail.uz", "loyaltyPoints": 200, "totalPurchases": 5, "createdBy": owner_id},
    ]
    customer_results = await db["customers"].insert_many(customers_data)
    customer_ids = customer_results.inserted_ids

    # 6. Create Historical Sales
    sales_data = []
    for i in range(20):
        sale_date = datetime.utcnow() - timedelta(days=random.randint(0, 60))
        selling_price = random.randint(800000, 1500000)
        sales_data.append({
            "items": [{"shoeId": random.choice(shoe_ids), "quantity": 1, "price": selling_price, "size": "42"}],
            "totalAmount": selling_price,
            "paymentMethod": random.choice(["Cash", "Card", "Click", "Payme"]),
            "customerId": random.choice(customer_ids),
            "date": sale_date,
            "createdBy": owner_id
        })
    await db["sales"].insert_many(sales_data)

    # 7. Create New Arrivals
    arrivals_data = [
        {"name": "Nike Air Max 2026", "brandId": brand_ids[0], "expectedDate": datetime.utcnow() + timedelta(days=10), "status": "Pending", "createdBy": owner_id},
        {"name": "Adidas Futurecraft", "brandId": brand_ids[1], "expectedDate": datetime.utcnow() + timedelta(days=25), "status": "Shipped", "createdBy": owner_id}
    ]
    await db["newarrivals"].insert_many(arrivals_data)

    print(f"✅ Full Seed Completed!")
    print(f"   - 5 Brands & 5 Types")
    print(f"   - 10 Shoes with Central Asian sizes (38-45)")
    print(f"   - 3 Customers")
    print(f"   - 20 Historical Sales")
    print(f"   - 2 New Arrivals")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_v2())
