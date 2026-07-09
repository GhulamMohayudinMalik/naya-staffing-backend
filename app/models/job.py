from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

class Job(Base):
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=False)
    country = Column(String)
    work_type = Column(String) # Remote, Hybrid, On-site
    
    # Client who posted the job
    client_id = Column(Integer, ForeignKey("user.id"))
    client = relationship("User", backref="posted_jobs")
    
    # Admin approval status
    is_approved = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
