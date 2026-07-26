from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class CustomerCreate(BaseModel):
    name: str
    email: EmailStr  # Pydantic validates email format
    company_name: Optional[str] = None


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: str
    company_name: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
