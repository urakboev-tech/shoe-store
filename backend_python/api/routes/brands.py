from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any
from datetime import datetime
from bson import ObjectId

from core.database import get_database
from models.inventory import BrandCreate, BrandUpdate, BrandResponse, ShoeTypeCreate, ShoeTypeResponse
from models.user import UserResponse
from api.deps import get_current_user, get_current_owner

router = APIRouter()

# --- BRAND ROUTES ---

@router.post("/", response_model=BrandResponse)
async def create_brand(
    brand_in: BrandCreate,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    
    # Check duplicate
    existing_brand = await db["brands"].find_one({"name": {"$regex": f"^{brand_in.name}$", "$options": "i"}})
    if existing_brand:
        raise HTTPException(status_code=400, detail="Brand already exists")
        
    new_brand = brand_in.dict()
    new_brand["createdBy"] = ObjectId(current_user.id)
    new_brand["createdAt"] = datetime.utcnow()
    new_brand["updatedAt"] = datetime.utcnow()
    
    result = await db["brands"].insert_one(new_brand)
    created_brand = await db["brands"].find_one({"_id": result.inserted_id})
    
    created_brand["_id"] = str(created_brand["_id"])
    created_brand["createdBy"] = str(created_brand.get("createdBy", ""))
    return BrandResponse(**created_brand)

@router.get("/", response_model=List[BrandResponse])
async def get_brands(current_user: UserResponse = Depends(get_current_user)) -> Any:
    db = get_database()
    cursor = db["brands"].find({}).sort("name", 1)
    brands = await cursor.to_list(length=1000)
    
    results = []
    for item in brands:
        item["_id"] = str(item["_id"])
        item["createdBy"] = str(item.get("createdBy", ""))
        item.setdefault("createdAt", datetime.utcnow())
        item.setdefault("updatedAt", datetime.utcnow())
        results.append(BrandResponse(**item))
    return results

@router.put("/{brand_id}", response_model=BrandResponse)
async def update_brand(
    brand_id: str,
    brand_in: BrandUpdate,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    if not ObjectId.is_valid(brand_id):
        raise HTTPException(status_code=400, detail="Invalid ID")
        
    update_data = {k: v for k, v in brand_in.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data provided for update")
        
    update_data["updatedAt"] = datetime.utcnow()
    
    result = await db["brands"].update_one(
        {"_id": ObjectId(brand_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Brand not found")
        
    updated_brand = await db["brands"].find_one({"_id": ObjectId(brand_id)})
    updated_brand["createdBy"] = str(updated_brand["createdBy"])
    return BrandResponse(**{**updated_brand, "_id": str(updated_brand["_id"])})

# --- SHOE TYPE ROUTES ---

@router.post("/types/", response_model=ShoeTypeResponse)
async def create_shoe_type(
    type_in: ShoeTypeCreate,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    
    # Verify brand exists
    if not ObjectId.is_valid(type_in.brandId):
        raise HTTPException(status_code=400, detail="Invalid Brand ID")
    brand = await db["brands"].find_one({"_id": ObjectId(type_in.brandId)})
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
        
    new_type = type_in.dict()
    new_type["brandId"] = ObjectId(type_in.brandId)
    new_type["createdBy"] = ObjectId(current_user.id)
    new_type["createdAt"] = datetime.utcnow()
    new_type["updatedAt"] = datetime.utcnow()
    
    result = await db["shoetypes"].insert_one(new_type)
    created_type = await db["shoetypes"].find_one({"_id": result.inserted_id})
    
    created_type["_id"] = str(created_type["_id"])
    created_type["brandId"] = str(created_type.get("brandId", ""))
    created_type["createdBy"] = str(created_type.get("createdBy", ""))
    created_type.setdefault("createdAt", datetime.utcnow())
    created_type.setdefault("updatedAt", datetime.utcnow())
    created_type.setdefault("genderCategory", "Unisex")
    
    return ShoeTypeResponse(**created_type)

@router.get("/types/", response_model=List[ShoeTypeResponse])
async def get_shoe_types(
    brandId: str = None,
    current_user: UserResponse = Depends(get_current_user)
) -> Any:
    db = get_database()
    query = {}
    if brandId:
        if not ObjectId.is_valid(brandId):
            raise HTTPException(status_code=400, detail="Invalid Brand ID")
        query["brandId"] = ObjectId(brandId)
        
    cursor = db["shoetypes"].find(query).sort("name", 1)
    types = await cursor.to_list(length=1000)
    
    results = []
    for item in types:
        item["_id"] = str(item["_id"])
        item["brandId"] = str(item.get("brandId", ""))
        item["createdBy"] = str(item.get("createdBy", ""))
        item.setdefault("createdAt", datetime.utcnow())
        item.setdefault("updatedAt", datetime.utcnow())
        item.setdefault("genderCategory", "Unisex")
        results.append(ShoeTypeResponse(**item))
        
    return results
