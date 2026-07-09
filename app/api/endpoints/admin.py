from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.api import deps
from app.models.job import Job
from app.models.user import User
from app.models.application import Application
from app.schemas.job import Job as JobSchema, JobCreate, JobUpdate
from app.schemas.user import User as UserSchema
from app.schemas.application import Application as ApplicationSchema
import zipfile
import io
from fastapi.responses import StreamingResponse
import os
from datetime import datetime

router = APIRouter()

# ----------------- USERS -----------------
@router.get("/users", response_model=List[UserSchema])
def get_all_users(
    db: Session = Depends(deps.get_db),
    role: Optional[str] = None,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    query = db.query(User).filter(User.deleted_at == None)
    if role:
        query = query.filter(User.role == role)
    return query.order_by(User.created_at.desc()).all()

@router.put("/users/{user_id}/verify", response_model=UserSchema)
def verify_user(
    *,
    db: Session = Depends(deps.get_db),
    user_id: int,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_verified = True
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{user_id}/suspend", response_model=UserSchema)
def suspend_user(
    *,
    db: Session = Depends(deps.get_db),
    user_id: int,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.deleted_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user

# ----------------- JOBS -----------------
@router.get("/jobs/pending", response_model=List[JobSchema])
def get_pending_jobs(
    db: Session = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    jobs = db.query(Job).filter(Job.is_approved == False).all()
    return jobs

@router.put("/jobs/{job_id}/approve", response_model=JobSchema)
def approve_job(
    *,
    db: Session = Depends(deps.get_db),
    job_id: int,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.is_approved = True
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Trigger Job Alerts
    from app.core.email import send_job_alert_email
    alert_users = db.query(User).filter(
        User.job_alerts_enabled == True,
        User.job_title.ilike(f"%{job.title}%"),
        User.deleted_at == None
    ).all()
    
    for alert_user in alert_users:
        send_job_alert_email(alert_user.email, job.title, job.id)
        
    return job

@router.post("/jobs", response_model=JobSchema)
def create_internal_job(
    *,
    db: Session = Depends(deps.get_db),
    job_in: JobCreate,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    # Admin posted job is automatically approved and bound to admin's user ID
    job = Job(
        title=job_in.title,
        description=job_in.description,
        country=job_in.country,
        work_type=job_in.work_type,
        client_id=current_admin.id,
        is_approved=True
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@router.put("/jobs/{job_id}", response_model=JobSchema)
def update_job(
    *,
    db: Session = Depends(deps.get_db),
    job_id: int,
    job_in: JobUpdate,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    update_data = job_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)
        
    db.commit()
    db.refresh(job)
    return job

# ----------------- APPLICATIONS / ATS -----------------
class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    internal_notes: Optional[str] = None

@router.get("/applications", response_model=List[ApplicationSchema])
def get_all_applications(
    db: Session = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    return db.query(Application).order_by(Application.created_at.desc()).all()

@router.put("/applications/{app_id}", response_model=ApplicationSchema)
def update_application(
    *,
    db: Session = Depends(deps.get_db),
    app_id: int,
    app_in: ApplicationUpdate,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    application = db.query(Application).filter(Application.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
        
    if app_in.status is not None:
        application.status = app_in.status
    if app_in.internal_notes is not None:
        application.internal_notes = app_in.internal_notes
        
    db.commit()
    db.refresh(application)
    return application

# ----------------- RESUMES -----------------
@router.get("/resumes/search", response_model=List[UserSchema])
def search_resumes(
    db: Session = Depends(deps.get_db),
    title: Optional[str] = None,
    country: Optional[str] = None,
    work_type: Optional[str] = None,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    query = db.query(User).filter(User.role == "job_seeker", User.deleted_at == None)
    if title:
        query = query.filter(User.job_title.ilike(f"%{title}%"))
    if country:
        query = query.filter(User.country.ilike(f"%{country}%"))
    if work_type:
        query = query.filter(User.work_type_preference.ilike(f"%{work_type}%"))
    return query.all()

@router.get("/resumes/download-bulk")
def download_bulk_resumes(
    db: Session = Depends(deps.get_db),
    title: Optional[str] = None,
    country: Optional[str] = None,
    work_type: Optional[str] = None,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    query = db.query(User).filter(User.role == "job_seeker", User.deleted_at == None, User.resume_url != None)
    if title:
        query = query.filter(User.job_title.ilike(f"%{title}%"))
    if country:
        query = query.filter(User.country.ilike(f"%{country}%"))
    if work_type:
        query = query.filter(User.work_type_preference.ilike(f"%{work_type}%"))
    users = query.all()
    if not users:
        raise HTTPException(status_code=404, detail="No resumes found")
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for user in users:
            filename = user.resume_url.split("/")[-1]
            filepath = os.path.join("uploads", "resumes", filename)
            if os.path.exists(filepath):
                zip_file.write(filepath, arcname=f"{user.full_name or 'Unknown'}_{filename}")
                
    zip_buffer.seek(0)
    return StreamingResponse(
        zip_buffer, 
        media_type="application/x-zip-compressed", 
        headers={"Content-Disposition": "attachment; filename=resumes.zip"}
    )
