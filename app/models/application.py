from sqlalchemy import Column, Integer, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

class Application(Base):
    id = Column(Integer, primary_key=True, index=True)
    
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("job.id"), nullable=False)
    
    status = Column(String, default="applied") # applied, reviewing, rejected, accepted
    internal_notes = Column(String, nullable=True) # Admin notes for ATS
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", backref="applications")
    job = relationship("Job", backref="applications")
