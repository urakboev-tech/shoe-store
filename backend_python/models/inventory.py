from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime
from bson import ObjectId
from models.user import PyObjectId

# --- Brand Models ---
class BrandBase(BaseModel):
    name: str = Field(..., min_length=2)
    description: Optional[str] = None
    logoUrl: Optional[str] = None

class BrandCreate(BrandBase):
    pass

class BrandUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    logoUrl: Optional[str] = None

class BrandResponse(BrandBase):
    id: str = Field(alias="_id")
    createdBy: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        populate_by_name = True

# --- ShoeType Models ---
class ShoeTypeBase(BaseModel):
    name: str = Field(..., min_length=2)
    brandId: PyObjectId
    description: Optional[str] = None
    genderCategory: str = Field(default="Unisex", pattern="^(Men|Women|Unisex|Kids)$")

class ShoeTypeCreate(ShoeTypeBase):
    pass

class ShoeTypeResponse(ShoeTypeBase):
    id: str = Field(alias="_id")
    brandId: str
    createdBy: str
    createdAt: datetime
    updatedAt: datetime
    brand: Optional[Any] = None # Populated field

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# --- Shoe Variant & Shoe Models ---
class ShoeVariant(BaseModel):
    size: str
    color: str
    quantity: int = Field(ge=0)
    inTrial: int = Field(default=0, ge=0)
    sku: str

class ShoeBase(BaseModel):
    name: str = Field(..., min_length=2)
    brandId: PyObjectId
    typeId: PyObjectId
    material: str
    mrp: float = Field(gt=0)
    sellingPrice: float = Field(gt=0)
    expectedArrivalDate: Optional[datetime] = None
    images: List[str] = []

class ShoeCreate(ShoeBase):
    variants: List[ShoeVariant]

class ShoeUpdate(BaseModel):
    name: Optional[str] = None
    brandId: Optional[PyObjectId] = None
    typeId: Optional[PyObjectId] = None
    material: Optional[str] = None
    mrp: Optional[float] = None
    sellingPrice: Optional[float] = None
    variants: Optional[List[ShoeVariant]] = None
    images: Optional[List[str]] = None

class ShoeResponse(ShoeBase):
    id: str = Field(alias="_id")
    variants: List[ShoeVariant]
    brandId: str
    typeId: str
    createdBy: str
    createdAt: datetime
    updatedAt: datetime
    
    brand: Optional[Any] = None     # For populated data
    shoeType: Optional[Any] = None  # For populated data

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# --- New Arrival Models ---
class NewArrivalBase(BaseModel):
    name: str = Field(..., min_length=2)
    brandId: PyObjectId
    typeId: PyObjectId
    size: str
    color: str
    expectedQuantity: int = Field(ge=1)
    sellingPrice: float = Field(gt=0)
    expectedDate: datetime
    images: List[str] = []
    status: str = Field(default="pending", pattern="^(pending|arrived)$")
    convertedToShoe: bool = False

class NewArrivalCreate(NewArrivalBase):
    pass

class NewArrivalResponse(NewArrivalBase):
    id: str = Field(alias="_id")
    createdBy: str
    createdAt: datetime
    updatedAt: datetime
    
    brand: Optional[Any] = None
    shoeType: Optional[Any] = None

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
