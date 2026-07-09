from typing import Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api import deps
from app.models.inquiry import Inquiry
from app.models.user import User
from app.schemas.inquiry import Inquiry as InquirySchema, InquiryCreate

router = APIRouter()

@router.post("/", response_model=InquirySchema)
def create_inquiry(
    *,
    db: Session = Depends(deps.get_db),
    inquiry_in: InquiryCreate,
) -> Any:
    """
    Submit a new inquiry (Support Ticket or Client Inquiry).
    """
    inquiry = Inquiry(**inquiry_in.model_dump())
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return inquiry

@router.get("/", response_model=List[InquirySchema])
def get_inquiries(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_admin),
    inquiry_type: str = None,
) -> Any:
    """
    Get inquiries (Admin only). Can filter by inquiry_type.
    """
    query = db.query(Inquiry)
    if inquiry_type:
        query = query.filter(Inquiry.inquiry_type == inquiry_type)
    return query.order_by(Inquiry.created_at.desc()).all()

@router.put("/{inquiry_id}/resolve", response_model=InquirySchema)
def resolve_inquiry(
    *,
    db: Session = Depends(deps.get_db),
    inquiry_id: int,
    current_user: User = Depends(deps.get_current_admin),
) -> Any:
    """
    Mark an inquiry as resolved (Admin only).
    """
    inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
    if inquiry:
        inquiry.is_resolved = True
        db.commit()
        db.refresh(inquiry)
    return inquiry
