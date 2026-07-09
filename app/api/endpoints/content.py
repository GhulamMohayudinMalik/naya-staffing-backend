from typing import Any, List, Optional
import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.api import deps
from app.models.post import Post
from app.models.user import User
from app.schemas.post import Post as PostSchema, PostCreate, PostUpdate

router = APIRouter()

@router.get("/", response_model=List[PostSchema])
def get_posts(
    db: Session = Depends(deps.get_db),
    post_type: Optional[str] = None,
    is_published: Optional[bool] = None,
) -> Any:
    """
    Retrieve posts (Blogs and Case Studies).
    """
    query = db.query(Post)
    if post_type:
        query = query.filter(Post.post_type == post_type)
    if is_published is not None:
        query = query.filter(Post.is_published == is_published)
    return query.order_by(Post.created_at.desc()).all()

@router.get("/slug/{slug}", response_model=PostSchema)
def get_post_by_slug(
    slug: str,
    db: Session = Depends(deps.get_db),
) -> Any:
    post = db.query(Post).filter(Post.slug == slug).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@router.get("/{post_id}", response_model=PostSchema)
def get_post(
    post_id: int,
    db: Session = Depends(deps.get_db),
) -> Any:
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@router.post("/", response_model=PostSchema)
def create_post(
    *,
    db: Session = Depends(deps.get_db),
    post_in: PostCreate,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    post = Post(**post_in.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

@router.put("/{post_id}", response_model=PostSchema)
def update_post(
    *,
    db: Session = Depends(deps.get_db),
    post_id: int,
    post_in: PostUpdate,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    update_data = post_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
        
    db.commit()
    db.refresh(post)
    return post

@router.delete("/{post_id}")
def delete_post(
    *,
    db: Session = Depends(deps.get_db),
    post_id: int,
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    db.delete(post)
    db.commit()
    return {"success": True}

@router.post("/upload-image")
async def upload_image(
    file: UploadFile = File(...),
    current_admin: User = Depends(deps.get_current_admin),
) -> Any:
    upload_dir = "uploads/cms_images"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    return {"image_url": f"/uploads/cms_images/{filename}"}
