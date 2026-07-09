import os
import sys
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.job import Job
from app.models.application import Application

def run_cleanup():
    """
    Permanently deletes users (and their data) who have been soft-deleted for more than 30 days.
    This script is designed to be run as a daily cron job on the production server.
    """
    db = SessionLocal()
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
        
        # Find all users deleted before the cutoff date
        users_to_delete = db.query(User).filter(
            User.deleted_at != None,
            User.deleted_at <= cutoff_date.replace(tzinfo=None)
        ).all()
        
        if not users_to_delete:
            print("No users found to permanently delete.")
            return

        print(f"Found {len(users_to_delete)} user(s) to permanently delete.")
        
        for user in users_to_delete:
            print(f"Permanently deleting user: {user.email}")
            
            # Delete their resumes from disk if they exist
            if user.resume_url:
                filename = user.resume_url.split("/")[-1]
                filepath = os.path.join("uploads", "resumes", filename)
                if os.path.exists(filepath):
                    os.remove(filepath)
                    print(f"  -> Deleted resume: {filepath}")
            
            # Delete their applications
            db.query(Application).filter(Application.user_id == user.id).delete()
            
            # If they are a client, delete their posted jobs
            if user.role == "client":
                db.query(Job).filter(Job.client_id == user.id).delete()
                
            # Finally, delete the user record
            db.delete(user)
            
        db.commit()
        print("Cleanup completed successfully.")
        
    except Exception as e:
        print(f"Error during cleanup: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # Ensure app directory is in the path
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    run_cleanup()
