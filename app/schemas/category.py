from pydantic import BaseModel

class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id: int

    # Pydantic v2: allow creation from ORM attributes
    model_config = {"from_attributes": True}
