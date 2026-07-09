from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.job import Job
from app.schemas.user import User

class ApplicationBase(BaseModel):
    status: Optional[str] = "applied"

class ApplicationCreate(ApplicationBase):
    job_id: int

class ApplicationUpdate(ApplicationBase):
    pass

class Application(ApplicationBase):
    id: int
    user_id: int
    job_id: int
    created_at: Optional[datetime] = None
    
    # We can include nested models if needed
    # job: Optional[Job] = None
    # user: Optional[User] = None

    class Config:
        from_attributes = True
