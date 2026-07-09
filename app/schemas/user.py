from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    phone: Optional[str] = None
    country: Optional[str] = None
    job_title: Optional[str] = None
    work_type_preference: Optional[str] = None
    gender: Optional[str] = None
    visa_required: Optional[str] = None
    previous_projects: Optional[str] = None
    disability_status: Optional[str] = None
    hispanic_latino: Optional[str] = None
    previous_job_title: Optional[str] = None
    permanent_address: Optional[str] = None
    veteran_status: Optional[str] = None
    postal_code: Optional[str] = None
    city: Optional[str] = None
    race: Optional[str] = None
    salary_range: Optional[str] = None
    current_working: Optional[str] = None
    state_province: Optional[str] = None
    remote_target_countries: Optional[str] = None
    require_work_sponsorship: Optional[str] = None
    county: Optional[str] = None
    desire_start_date: Optional[str] = None
    github_link: Optional[str] = None
    linkedin_url: Optional[str] = None
    desired_position: Optional[str] = None
    date_of_birth: Optional[str] = None
    age: Optional[int] = None
    working_hours: Optional[str] = None
    expected_salary_hourly_yearly: Optional[str] = None
    employment_restrictions: Optional[str] = None
    security_clearance: Optional[str] = None
    is_actively_looking: Optional[bool] = True
    job_alerts_enabled: Optional[bool] = False

class UserCreate(UserBase):
    password: str
    role: Optional[str] = "job_seeker"

class UserUpdate(UserBase):
    password: Optional[str] = None
    resume_url: Optional[str] = None

class User(UserBase):
    id: int
    role: str
    is_verified: bool
    resume_url: Optional[str] = None
    last_updated: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
