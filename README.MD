# 1. Apply the Alembic migrations to generate the Postgres tables
.\venv\Scripts\alembic.exe upgrade head

# 2. Generate the default "shery" admin account
.\venv\Scripts\python.exe scripts/seed_admin.py

# 3. Start the FastAPI backend server
.\venv\Scripts\uvicorn.exe app.main:app --reload --port 8000


# Admin User
## Email: admin@nayastaffing.com
## Password: password123

# Employers
## Email 1: employer1@techcorp.com
## Email 2: employer2@buildinc.com
## Password: password123

# Job Seekers
##  Email 1: john.doe@example.com
##  Email 2: jane.smith@example.com
##  Password: password123