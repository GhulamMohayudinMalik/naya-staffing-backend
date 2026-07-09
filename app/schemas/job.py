from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class JobBase(BaseModel):
    title: str
    description: str
    country: Optional[str] = None
    work_type: Optional[str] = None

class JobCreate(JobBase):
    pass

class JobUpdate(JobBase):
    title: Optional[str] = None
    description: Optional[str] = None
    is_approved: Optional[bool] = None

class Job(JobBase):
    id: int
    client_id: int
    is_approved: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
