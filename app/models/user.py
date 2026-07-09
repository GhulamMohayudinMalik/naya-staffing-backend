from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.base_class import Base

class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, index=True)
    phone = Column(String)
    
    # role: 'admin', 'client', 'job_seeker'
    role = Column(String, default="job_seeker", nullable=False)
    
    # Profile details
    country = Column(String)
    job_title = Column(String, index=True)
    work_type_preference = Column(String) # Remote, Hybrid, On-site
    
    # Extended 33 Fields
    gender = Column(String)
    visa_required = Column(String)
    previous_projects = Column(String)
    disability_status = Column(String)
    hispanic_latino = Column(String)
    previous_job_title = Column(String)
    permanent_address = Column(String)
    veteran_status = Column(String)
    postal_code = Column(String)
    city = Column(String)
    race = Column(String)
    salary_range = Column(String)
    current_working = Column(String)
    state_province = Column(String)
    remote_target_countries = Column(String)
    require_work_sponsorship = Column(String)
    county = Column(String)
    desire_start_date = Column(String)
    github_link = Column(String)
    linkedin_url = Column(String)
    desired_position = Column(String)
    date_of_birth = Column(String)
    age = Column(Integer)
    working_hours = Column(String)
    expected_salary_hourly_yearly = Column(String)
    employment_restrictions = Column(String)
    security_clearance = Column(String)
    
    # Resume file path
    resume_url = Column(String)
    
    # Status
    is_actively_looking = Column(Boolean, default=True)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # OTP & Verification
    is_verified = Column(Boolean, default=False)
    otp_code = Column(String, nullable=True)
    otp_expires_at = Column(DateTime(timezone=True), nullable=True)
    
    job_alerts_enabled = Column(Boolean, default=False)
    
    # Track creation
    created_at = Column(DateTime(timezone=True), server_default=func.now())
