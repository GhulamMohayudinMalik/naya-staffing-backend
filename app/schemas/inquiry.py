from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class InquiryBase(BaseModel):
    inquiry_type: str
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    message: str

class InquiryCreate(InquiryBase):
    pass

class Inquiry(InquiryBase):
    id: int
    is_resolved: bool
    created_at: datetime

    class Config:
        from_attributes = True
