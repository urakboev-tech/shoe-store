from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Any
from datetime import datetime
from bson import ObjectId
import uuid

from core.database import get_database
from models.pos import SaleCreate, SaleResponse
from models.user import UserResponse
from api.deps import get_current_user, get_current_owner

router = APIRouter()

def generate_invoice_number():
    # Simple INV-YYYYMMDD-XXXX format
    date_str = datetime.utcnow().strftime("%Y%m%d")
    short_uuid = str(uuid.uuid4()).split("-")[0].upper()
    return f"INV-{date_str}-{short_uuid}"

@router.post("/", response_model=SaleResponse)
async def create_sale(
    sale_in: SaleCreate,
    current_user: UserResponse = Depends(get_current_user)
) -> Any:
    db = get_database()
    
    # 1. Verification and Stock updating
    for item in sale_in.items:
        shoe_id = ObjectId(item.shoeId)
        sku = item.variantSku
        qty = item.quantity
        
        # Check stock dynamically using MongoDB array filters
        shoe = await db["shoes"].find_one(
            {"_id": shoe_id, "variants.sku": sku, "variants.quantity": {"$gte": qty}}
        )
        
        if not shoe:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient stock or invalid product for SKU: {sku}"
            )

    # If all items are valid, deduct stock
    for item in sale_in.items:
        await db["shoes"].update_one(
            {"_id": ObjectId(item.shoeId), "variants.sku": item.variantSku},
            {"$inc": {"variants.$.quantity": -item.quantity}}
        )

    # 2. Update Customer Profile if provided
    if sale_in.customerId:
        if not ObjectId.is_valid(sale_in.customerId):
            raise HTTPException(status_code=400, detail="Invalid Customer ID")
            
        points_earned = int(sale_in.totalAmount / 100) # 1 point per $100
        
        await db["customers"].update_one(
            {"_id": ObjectId(sale_in.customerId)},
            {
                "$inc": {
                    "totalPurchases": 1,
                    "totalSpent": sale_in.totalAmount,
                    "loyaltyPoints": points_earned
                }
            }
        )

    # 3. Save the Transaction
    new_sale = sale_in.dict()
    new_sale["customerId"] = ObjectId(sale_in.customerId) if sale_in.customerId else None
    
    # Convert item embedded ObjectIds
    for it in new_sale["items"]:
        it["shoeId"] = ObjectId(it["shoeId"])

    new_sale["invoiceNumber"] = generate_invoice_number()
    new_sale["cashierId"] = ObjectId(current_user.id)
    new_sale["createdAt"] = datetime.utcnow()
    new_sale["updatedAt"] = datetime.utcnow()
    
    result = await db["sales"].insert_one(new_sale)
    created_sale = await db["sales"].find_one({"_id": result.inserted_id})
    
    # Simple Formatting for Response
    created_sale["_id"] = str(created_sale["_id"])
    created_sale["cashierId"] = str(created_sale["cashierId"])
    if created_sale.get("customerId"):
        created_sale["customerId"] = str(created_sale["customerId"])
        
    for it in created_sale["items"]:
        it["shoeId"] = str(it["shoeId"])

    return SaleResponse(**created_sale)

@router.get("/", response_model=Any)
async def get_recent_sales(
    limit: int = 10,
    current_user: UserResponse = Depends(get_current_owner) # Only owner sees all general sales by default
) -> Any:
    db = get_database()
    
    pipeline = [
        {"$sort": {"createdAt": -1}},
        {"$limit": limit},
        {
            "$lookup": {
                "from": "customers",
                "localField": "customerId",
                "foreignField": "_id",
                "as": "customer"
            }
        },
        {"$unwind": {"path": "$customer", "preserveNullAndEmptyArrays": True}}
    ]
    
    cursor = db["sales"].aggregate(pipeline)
    sales = await cursor.to_list(length=limit)
    
    formatted_sales = []
    for s in sales:
        s["_id"] = str(s["_id"])
        s["cashierId"] = str(s["cashierId"])
        
        if s.get("customerId"):
            s["customerId"] = str(s["customerId"])
            
        for it in s["items"]:
            it["shoeId"] = str(it["shoeId"])
            
        if s.get("customer"):
            s["customer"]["_id"] = str(s["customer"]["_id"])
            s["customer"]["createdBy"] = str(s["customer"]["createdBy"])

        formatted_sales.append(s)
        
    return formatted_sales
