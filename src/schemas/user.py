from pydantic import BaseModel, EmailStr, ConfigDict


class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr


class UserRead(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
