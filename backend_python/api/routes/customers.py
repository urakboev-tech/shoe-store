from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Any, Optional
from datetime import datetime
from bson import ObjectId

from core.database import get_database
from models.pos import CustomerCreate, CustomerUpdate, CustomerResponse
from models.user import UserResponse
from api.deps import get_current_user

router = APIRouter()

@router.post("/", response_model=CustomerResponse)
async def create_customer(
    customer_in: CustomerCreate,
    current_user: UserResponse = Depends(get_current_user)
) -> Any:
    db = get_database()
    
    # Check duplicate phone
    existing = await db["customers"].find_one({"phone": customer_in.phone})
    if existing:
        raise HTTPException(status_code=400, detail="Customer with this phone already exists")
        
    new_customer = customer_in.dict()
    new_customer["totalPurchases"] = 0
    new_customer["totalSpent"] = 0
    new_customer["loyaltyPoints"] = 0
    new_customer["createdBy"] = ObjectId(current_user.id)
    new_customer["createdAt"] = datetime.utcnow()
    new_customer["updatedAt"] = datetime.utcnow()
    
    result = await db["customers"].insert_one(new_customer)
    created_customer = await db["customers"].find_one({"_id": result.inserted_id})
    
    created_customer["_id"] = str(created_customer["_id"])
    created_customer["createdBy"] = str(created_customer["createdBy"])
    return CustomerResponse(**created_customer)

@router.get("/", response_model=Any)
async def get_customers(
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    current_user: UserResponse = Depends(get_current_user)
) -> Any:
    db = get_database()
    
    query = {}
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"phone": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
        
    skip = (page - 1) * limit
    cursor = db["customers"].find(query).sort("createdAt", -1).skip(skip).limit(limit)
    customers = await cursor.to_list(length=limit)
    total = await db["customers"].count_documents(query)
    
    results = []
    for c in customers:
        c["_id"] = str(c["_id"])
        c["createdBy"] = str(c["createdBy"])
        results.append(CustomerResponse(**c))
        
    return {
        "customers": results,
        "totalPages": (total + limit - 1) // limit,
        "currentPage": page,
        "totalCount": total
    }

@router.get("/{id}", response_model=CustomerResponse)
async def get_customer(id: str, current_user: UserResponse = Depends(get_current_user)) -> Any:
    db = get_database()
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid ID")
        
    customer = await db["customers"].find_one({"_id": ObjectId(id)})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
        
    customer["_id"] = str(customer["_id"])
    customer["createdBy"] = str(customer["createdBy"])
    return CustomerResponse(**customer)
