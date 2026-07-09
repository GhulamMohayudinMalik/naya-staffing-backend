import os
import sys

# Ensure app directory is in the path so we can import from 'app'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def seed_admin():
    db = SessionLocal()
    try:
        admin_email = "shery@nayastaffing.com"  # Default admin email
        admin_user = db.query(User).filter(User.email == admin_email).first()
        
        if not admin_user:
            print("Seeding default admin user...")
            hashed_password = get_password_hash("Admin@Naya2026!") # Strong default password
            
            admin_user = User(
                email=admin_email,
                hashed_password=hashed_password,
                full_name="Shery Admin",
                role="admin",
                is_verified=True
            )
            db.add(admin_user)
            db.commit()
            print("Admin user seeded successfully!")
            print(f"Email: {admin_email}")
            print("Password: Admin@Naya2026!")
        else:
            print("Admin user already exists.")
            
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure app directory is in the path
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    seed_admin()
