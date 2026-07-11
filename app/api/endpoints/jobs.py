from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.job import Job
from app.models.application import Application
from app.models.user import User
from app.schemas.job import Job as JobSchema, JobCreate
from app.schemas.application import Application as ApplicationSchema, ApplicationCreate, ApplicationWithDetails

router = APIRouter()

@router.get("/", response_model=List[JobSchema])
def read_jobs(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve approved jobs.
    """
    jobs = db.query(Job).filter(Job.is_approved == True).offset(skip).limit(limit).all()
    return jobs

@router.post("/", response_model=JobSchema)
def create_job(
    *,
    db: Session = Depends(deps.get_db),
    job_in: JobCreate,
    current_user: User = Depends(deps.get_current_client),
) -> Any:
    """
    Create new job (Client only). Will be pending approval.
    """
    job = Job(**job_in.model_dump(), client_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@router.post("/{job_id}/apply", response_model=ApplicationSchema)
def apply_job(
    *,
    db: Session = Depends(deps.get_db),
    job_id: int,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Apply for a job.
    """
    job = db.query(Job).filter(Job.id == job_id, Job.is_approved == True).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or not approved")
        
    application = db.query(Application).filter(Application.job_id == job_id, Application.user_id == current_user.id).first()
    if application:
        raise HTTPException(status_code=400, detail="Already applied to this job")
        
    application = Application(job_id=job_id, user_id=current_user.id)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application

@router.get("/my-applications", response_model=List[ApplicationSchema])
def get_my_applications(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get all applications for current user.
    """
    applications = db.query(Application).filter(Application.user_id == current_user.id).all()
    return applications

@router.get("/my-jobs", response_model=List[JobSchema])
def get_my_jobs(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_client),
) -> Any:
    """
    Get all jobs posted by current client.
    """
    jobs = db.query(Job).filter(Job.client_id == current_user.id).all()
    return jobs

@router.get("/employer-applications", response_model=List[ApplicationWithDetails])
def get_employer_applications(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_client),
) -> Any:
    """
    Get all applications for all jobs posted by the current employer.
    """
    applications = db.query(Application).join(Job).filter(Job.client_id == current_user.id).all()
    return applications

@router.put("/applications/{app_id}/status", response_model=ApplicationSchema)
def update_application_status(
    *,
    db: Session = Depends(deps.get_db),
    app_id: int,
    status: str,
    current_user: User = Depends(deps.get_current_client),
) -> Any:
    """
    Update the status of an application for a job owned by the current employer.
    """
    application = db.query(Application).join(Job).filter(
        Application.id == app_id, 
        Job.client_id == current_user.id
    ).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found or you don't have permission")
        
    application.status = status
    db.add(application)
    db.commit()
    db.refresh(application)
    return application
