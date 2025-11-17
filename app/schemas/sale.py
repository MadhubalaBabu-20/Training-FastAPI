from pydantic import BaseModel
from datetime import datetime

class SaleCreate(BaseModel):
    product_id: int
    quantity: int
    sold_to: str

class SaleOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    sold_to: str
    created_at: datetime

    # Pydantic v2: allow creation from ORM attributes
    model_config = {"from_attributes": True}
