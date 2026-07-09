from typing import Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.api import deps
from app.models.user import User
from app.schemas.user import User as UserSchema, UserUpdate
import os
from datetime import datetime

router = APIRouter()

@router.get("/me", response_model=UserSchema)
def read_user_me(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get current user.
    """
    return current_user

@router.put("/me", response_model=UserSchema)
def update_user_me(
    *,
    db: Session = Depends(deps.get_db),
    user_in: UserUpdate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Update own user.
    """
    user_data = user_in.model_dump(exclude_unset=True)
    if "password" in user_data and user_data["password"]:
        from app.core.security import get_password_hash
        user_data["hashed_password"] = get_password_hash(user_data["password"])
        del user_data["password"]
    
    for field in user_data:
        setattr(current_user, field, user_data[field])
    
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/me/resume")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Upload resume.
    """
    upload_dir = "uploads/resumes"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = file.filename.split(".")[-1]
    filename = f"{current_user.id}_{datetime.utcnow().timestamp()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    current_user.resume_url = f"/static/resumes/{filename}"
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    
    return {"resume_url": current_user.resume_url}

@router.delete("/me")
def delete_user_me(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Soft delete own user. Can be recovered within 30 days.
    """
    current_user.deleted_at = datetime.utcnow()
    db.add(current_user)
    db.commit()
    return {"msg": "User deleted successfully. You have 30 days to recover your account by logging in."}
