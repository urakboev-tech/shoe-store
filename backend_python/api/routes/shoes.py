from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Any, Optional
from datetime import datetime
from bson import ObjectId

from core.database import get_database
from models.inventory import ShoeCreate, ShoeUpdate, ShoeResponse
from models.user import UserResponse
from api.deps import get_current_user, get_current_owner

router = APIRouter()

@router.post("/", response_model=ShoeResponse)
async def create_shoe(
    shoe_in: ShoeCreate,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    
    # Validation checks
    if not ObjectId.is_valid(shoe_in.brandId) or not ObjectId.is_valid(shoe_in.typeId):
        raise HTTPException(status_code=400, detail="Invalid Brand or Type ID")
        
    brand = await db["brands"].find_one({"_id": ObjectId(shoe_in.brandId)})
    shoe_type = await db["shoetypes"].find_one({"_id": ObjectId(shoe_in.typeId)})
    
    if not brand or not shoe_type:
        raise HTTPException(status_code=404, detail="Brand or Shoe Type not found")
        
    # Ensure SKUs are unique inside the variants list
    skus = [v.sku for v in shoe_in.variants]
    if len(skus) != len(set(skus)):
        raise HTTPException(status_code=400, detail="Duplicate SKUs within variants not allowed")

    # Check if SKU already exists in database
    for sku in skus:
        existing = await db["shoes"].find_one({"variants.sku": sku})
        if existing:
            raise HTTPException(status_code=400, detail=f"Shoe with SKU {sku} already exists")

    new_shoe = shoe_in.dict()
    new_shoe["brandId"] = ObjectId(shoe_in.brandId)
    new_shoe["typeId"] = ObjectId(shoe_in.typeId)
    new_shoe["createdBy"] = ObjectId(current_user.id)
    new_shoe["createdAt"] = datetime.utcnow()
    new_shoe["updatedAt"] = datetime.utcnow()
    
    result = await db["shoes"].insert_one(new_shoe)
    created_shoe = await db["shoes"].find_one({"_id": result.inserted_id})
    
    # Format for response
    created_shoe["_id"] = str(created_shoe["_id"])
    created_shoe["brandId"] = str(created_shoe["brandId"])
    created_shoe["typeId"] = str(created_shoe["typeId"])
    created_shoe["createdBy"] = str(created_shoe["createdBy"])
    
    return ShoeResponse(**created_shoe)

@router.get("/", response_model=Any)
async def get_shoes(
    search: Optional[str] = None,
    brand: Optional[str] = None,
    type: Optional[str] = None,
    lowStock: Optional[bool] = False,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    current_user: UserResponse = Depends(get_current_user)
) -> Any:
    db = get_database()
    
    query = {}
    
    # Apply Filters
    if brand and ObjectId.is_valid(brand):
        query["brandId"] = ObjectId(brand)
    if type and ObjectId.is_valid(type):
        query["typeId"] = ObjectId(type)
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"variants.sku": {"$regex": search, "$options": "i"}}
        ]
        
    if lowStock:
        query["variants"] = {
            "$elemMatch": {"quantity": {"$lt": 5}}
        }

    # Execute Find with Aggregation to simulate Mongoose population
    pipeline = [
        {"$match": query},
        {"$sort": {"createdAt": -1}},
        {"$skip": (page - 1) * limit},
        {"$limit": limit},
        {
            "$lookup": {
                "from": "brands",
                "localField": "brandId",
                "foreignField": "_id",
                "as": "brand"
            }
        },
        {
            "$lookup": {
                "from": "shoetypes",
                "localField": "typeId",
                "foreignField": "_id",
                "as": "shoeType"
            }
        },
        {"$unwind": {"path": "$brand", "preserveNullAndEmptyArrays": True}},
        {"$unwind": {"path": "$shoeType", "preserveNullAndEmptyArrays": True}}
    ]

    cursor = db["shoes"].aggregate(pipeline)
    shoes = await cursor.to_list(length=limit)
    
    total = await db["shoes"].count_documents(query)
    
    # Stringify IDs for Pydantic
    formatted_shoes = []
    for ds in shoes:
        ds["_id"] = str(ds["_id"])
        ds["brandId"] = str(ds["brandId"])
        ds["typeId"] = str(ds["typeId"])
        ds["createdBy"] = str(ds.get("createdBy", ""))
        
        if "brand" in ds and ds["brand"]:
            ds["brand"]["_id"] = str(ds["brand"]["_id"])
            ds["brand"]["createdBy"] = str(ds["brand"].get("createdBy", ""))
        else:
            ds["brand"] = None
            
        if "shoeType" in ds and ds["shoeType"]:
            ds["shoeType"]["_id"] = str(ds["shoeType"]["_id"])
            ds["shoeType"]["brandId"] = str(ds["shoeType"]["brandId"])
            ds["shoeType"]["createdBy"] = str(ds["shoeType"].get("createdBy", ""))
        else:
            ds["shoeType"] = None

        formatted_shoes.append(ds)
        
    return {
        "shoes": formatted_shoes,
        "totalPages": (total + limit - 1) // limit,
        "currentPage": page,
        "totalCount": total
    }
