from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from models.user import PyObjectId

# --- Customer Models ---
class CustomerBase(BaseModel):
    name: str = Field(..., min_length=2)
    phone: str = Field(..., pattern="^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    address: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = Field(None, pattern="^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    address: Optional[str] = None

class CustomerResponse(CustomerBase):
    id: str = Field(alias="_id")
    totalPurchases: int = 0
    totalSpent: float = 0
    loyaltyPoints: int = 0
    createdBy: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        populate_by_name = True

# --- Sales Models (POS) ---
class SaleItem(BaseModel):
    shoeId: PyObjectId
    variantSku: str
    quantity: int = Field(gt=0)
    priceAtTime: float
    discountAtTime: float = 0

class SaleBase(BaseModel):
    customerId: Optional[PyObjectId] = None
    items: List[SaleItem] = Field(..., min_items=1)
    subtotal: float
    tax: float
    totalAmount: float
    paymentMethod: str = Field(pattern="^(Cash|Card|UPI)$")
    paymentStatus: str = Field(default="Completed", pattern="^(Pending|Completed|Refunded)$")
    notes: Optional[str] = None

class SaleCreate(SaleBase):
    pass

class SaleResponse(SaleBase):
    id: str = Field(alias="_id")
    invoiceNumber: str
    cashierId: str
    createdAt: datetime
    updatedAt: datetime
    customer: Optional[Any] = None # For population
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
