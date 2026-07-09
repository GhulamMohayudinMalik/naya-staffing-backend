from datetime import timedelta, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api import deps
from app.core import security
from app.core.config import settings
from app.models.user import User
from app.schemas.user import UserCreate, User as UserSchema
from app.schemas.token import Token
from app.core.email import generate_otp, send_otp_email

router = APIRouter()

@router.post("/login", response_model=Token)
def login_access_token(
    db: Session = Depends(deps.get_db), form_data: OAuth2PasswordRequestForm = Depends()
):
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Account not verified. Please verify your email with the OTP.")
        
    # If the user was soft-deleted, logging in restores their account
    if user.deleted_at:
        user.deleted_at = None
        db.commit()

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.post("/register", response_model=UserSchema)
def register_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: UserCreate,
):
    """
    Create new user and send OTP.
    """
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    user_data = user_in.model_dump(exclude={"password"})
    user_data["hashed_password"] = security.get_password_hash(user_in.password)
    
    # OTP Logic
    otp_code = generate_otp()
    user_data["otp_code"] = otp_code
    user_data["otp_expires_at"] = datetime.now(timezone.utc) + timedelta(minutes=10)
    user_data["is_verified"] = False
    
    db_user = User(**user_data)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Send email asynchronously (fire and forget for now)
    send_otp_email(db_user.email, otp_code)
    
    return db_user

@router.post("/verify-otp")
def verify_otp(
    email: str = Body(..., embed=True),
    otp: str = Body(..., embed=True),
    db: Session = Depends(deps.get_db)
):
    """
    Verify the OTP for a user account to activate it.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    if user.is_verified:
        return {"msg": "Account already verified"}
        
    if user.otp_code != otp:
        raise HTTPException(status_code=400, detail="Invalid OTP code")
        
    # Check expiry
    if user.otp_expires_at and datetime.now(timezone.utc) > user.otp_expires_at.replace(tzinfo=timezone.utc):
        raise HTTPException(status_code=400, detail="OTP code has expired")
        
    # Verify
    user.is_verified = True
    user.otp_code = None
    user.otp_expires_at = None
    db.commit()
    
    return {"msg": "Account successfully verified"}

@router.post("/forgot-password")
def forgot_password(
    email: str = Body(..., embed=True),
    db: Session = Depends(deps.get_db)
):
    """
    Generate OTP for password reset and send email.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Don't reveal if user exists or not for security
        return {"msg": "If your email is registered, you will receive an OTP."}
        
    otp_code = generate_otp()
    user.otp_code = otp_code
    user.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.commit()
    
    # Send email
    send_otp_email(user.email, otp_code)
    
    return {"msg": "If your email is registered, you will receive an OTP."}

@router.post("/reset-password")
def reset_password(
    email: str = Body(..., embed=True),
    otp: str = Body(..., embed=True),
    new_password: str = Body(..., embed=True),
    db: Session = Depends(deps.get_db)
):
    """
    Verify OTP and reset password.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    if user.otp_code != otp:
        raise HTTPException(status_code=400, detail="Invalid OTP code")
        
    if user.otp_expires_at and datetime.now(timezone.utc) > user.otp_expires_at.replace(tzinfo=timezone.utc):
        raise HTTPException(status_code=400, detail="OTP code has expired")
        
    user.hashed_password = security.get_password_hash(new_password)
    user.otp_code = None
    user.otp_expires_at = None
    db.commit()
    
    return {"msg": "Password reset successfully"}
