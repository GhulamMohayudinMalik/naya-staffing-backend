import os
import sys

# Ensure the root directory is in the PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def init_db(db: Session) -> None:
    # Check if admin already exists
    admin = db.query(User).filter(User.email == "admin@nayastaffing.com").first()
    if not admin:
        admin = User(
            email="admin@nayastaffing.com",
            hashed_password=get_password_hash("admin123!"), # Get password from Shery as requested, mock for now
            full_name="Shery",
            role="admin",
        )
        db.add(admin)
        db.commit()
        print("Default admin created: admin@nayastaffing.com / admin123!")
    else:
        print("Admin user already exists.")

if __name__ == "__main__":
    db = SessionLocal()
    init_db(db)
    db.close()
