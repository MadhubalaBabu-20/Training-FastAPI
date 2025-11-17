from pydantic import BaseModel
from typing import Optional

class ProductBase(BaseModel):
    name: str
    sku: Optional[str] = None
    description: Optional[str] = None
    price: float
    stock: int
    category_id: Optional[int]
    supplier_id: Optional[int]

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str]
    sku: Optional[str]
    description: Optional[str]
    price: Optional[float]
    stock: Optional[int]
    category_id: Optional[int]
    supplier_id: Optional[int]

class ProductOut(ProductBase):
    id: int
    is_active: bool = True

    # Pydantic v2: allow creation from ORM attributes
    model_config = {"from_attributes": True}
