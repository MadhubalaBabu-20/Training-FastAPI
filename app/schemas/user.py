from pydantic import BaseModel

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int

    # Pydantic v2: allow creation from ORM attributes
    model_config = {"from_attributes": True}
