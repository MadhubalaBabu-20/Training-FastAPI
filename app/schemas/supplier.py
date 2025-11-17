from pydantic import BaseModel

class SupplierBase(BaseModel):
    name: str
    contact: str | None = None

class SupplierCreate(SupplierBase):
    pass

class SupplierOut(SupplierBase):
        id: int

        # Pydantic v2: allow creation from ORM attributes
        model_config = {"from_attributes": True}
