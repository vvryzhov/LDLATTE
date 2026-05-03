from pydantic import BaseModel, EmailStr, Field


class UserCreateAdmin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    role: str = Field(pattern="^(admin|manager)$")


class UserOutAdmin(BaseModel):
    id: int
    email: str
    role: str

    model_config = {"from_attributes": True}
