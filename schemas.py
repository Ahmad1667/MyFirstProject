from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserResponse(UserCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
