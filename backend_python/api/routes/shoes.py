from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Any, Optional
from datetime import datetime
from bson import ObjectId

from core.database import get_database
from models.inventory import (
    ShoeCreate, ShoeUpdate, ShoeResponse, 
    NewArrivalCreate, NewArrivalResponse, ShoeVariant
)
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

# --- NEW ARRIVALS ENDPOINTS ---

@router.get("/arrivals/all", response_model=Any)
async def get_arrivals(current_user: UserResponse = Depends(get_current_user)) -> Any:
    db = get_database()
    pipeline = [
        {"$sort": {"createdAt": -1}},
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

    cursor = db["newarrivals"].aggregate(pipeline)
    arrivals = await cursor.to_list(length=1000)
    
    formatted_arrivals = []
    for d in arrivals:
        d["_id"] = str(d["_id"])
        d["brandId"] = str(d["brandId"])
        d["typeId"] = str(d["typeId"])
        d["createdBy"] = str(d.get("createdBy", ""))
        
        if "brand" in d and d["brand"]:
            d["brand"]["_id"] = str(d["brand"]["_id"])
            d["brand"]["createdBy"] = str(d["brand"].get("createdBy", ""))
        else:
            d["brand"] = None
            
        if "shoeType" in d and d["shoeType"]:
            d["shoeType"]["_id"] = str(d["shoeType"]["_id"])
            d["shoeType"]["brandId"] = str(d["shoeType"]["brandId"])
            d["shoeType"]["createdBy"] = str(d["shoeType"].get("createdBy", ""))
        else:
            d["shoeType"] = None

        formatted_arrivals.append(d)
        
    return {"arrivals": formatted_arrivals}

@router.post("/arrivals", response_model=NewArrivalResponse)
async def create_arrival(
    arrival_in: NewArrivalCreate,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    
    # Validate Brand and Type
    if not ObjectId.is_valid(arrival_in.brandId) or not ObjectId.is_valid(arrival_in.typeId):
        raise HTTPException(status_code=400, detail="Invalid Brand or Type ID")
        
    brand = await db["brands"].find_one({"_id": ObjectId(arrival_in.brandId)})
    shoe_type = await db["shoetypes"].find_one({"_id": ObjectId(arrival_in.typeId)})
    
    if not brand or not shoe_type:
        raise HTTPException(status_code=404, detail="Brand or Shoe Type not found")
        
    new_arrival = arrival_in.dict()
    new_arrival["brandId"] = ObjectId(arrival_in.brandId)
    new_arrival["typeId"] = ObjectId(arrival_in.typeId)
    new_arrival["createdBy"] = ObjectId(current_user.id)
    new_arrival["createdAt"] = datetime.utcnow()
    new_arrival["updatedAt"] = datetime.utcnow()
    
    result = await db["newarrivals"].insert_one(new_arrival)
    created_arrival = await db["newarrivals"].find_one({"_id": result.inserted_id})
    
    created_arrival["_id"] = str(created_arrival["_id"])
    created_arrival["brandId"] = str(created_arrival["brandId"])
    created_arrival["typeId"] = str(created_arrival["typeId"])
    created_arrival["createdBy"] = str(created_arrival["createdBy"])
    
    return NewArrivalResponse(**created_arrival)

@router.post("/arrivals/{arrival_id}/convert", response_model=Any)
async def convert_arrival(
    arrival_id: str,
    current_user: UserResponse = Depends(get_current_owner)
) -> Any:
    db = get_database()
    if not ObjectId.is_valid(arrival_id):
        raise HTTPException(status_code=400, detail="Invalid Arrival ID")
        
    arrival = await db["newarrivals"].find_one({"_id": ObjectId(arrival_id)})
    if not arrival:
        raise HTTPException(status_code=404, detail="Arrival not found")
        
    if arrival.get("convertedToShoe"):
        raise HTTPException(status_code=400, detail="Already converted to shoe inventory")
        
    # Create the shoe from arrival data
    sku = f"ARR-{arrival_id[-6:].upper()}"
    variant = ShoeVariant(
        size=arrival["size"],
        color=arrival["color"],
        quantity=arrival["expectedQuantity"],
        sku=sku
    )
    
    new_shoe = {
        "name": arrival["name"],
        "brandId": arrival["brandId"],
        "typeId": arrival["typeId"],
        "material": "Standard",
        "mrp": arrival["sellingPrice"],
        "sellingPrice": arrival["sellingPrice"],
        "variants": [variant.dict()],
        "images": arrival.get("images", []),
        "createdBy": ObjectId(current_user.id),
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    }
    
    await db["shoes"].insert_one(new_shoe)
    
    # Update arrival status
    await db["newarrivals"].update_one(
        {"_id": ObjectId(arrival_id)},
        {"$set": {"status": "arrived", "convertedToShoe": True, "updatedAt": datetime.utcnow()}}
    )
    
    return {"message": "Successfully converted to inventory"}
