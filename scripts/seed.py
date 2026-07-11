import sys
import os

# Add backend directory to sys.path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.post import Post
from app.models.user import User
from app.models.job import Job
from app.models.application import Application
from app.core.security import get_password_hash

def seed_cms(db: Session):
    # Insights Data
    blogs = [
        {
            "slug": "ai-sourcing",
            "title": "How AI and Data-Driven Talent Sourcing Can Improve Your Hiring Process",
            "content": "Did you know bad hires can cost companies big money? Some studies say it can be as much as 30% of the employee’s first-year salary. Finding the right people is tough, with more challenges every day. But there is a way to make it easier: AI and data-driven talent sourcing.\n\nThis approach uses smart technology to find the best candidates quickly. It helps you save time and make better choices. By the end of this article, you will see why it is a smart move for your business.\n\nAI takes the guesswork out of hiring. It looks at data to find people who match your needs perfectly. This means fewer mistakes and better results. It’s a game-changer for any company looking to grow.",
            "post_type": "blog",
            "is_published": True
        },
        {
            "slug": "volume-hiring",
            "title": "How to Use Automation and AI to Improve Volume Hiring in 2025",
            "content": "Are you ready for a change? The year 2025 will change how companies find lots of new workers. It’s not just about filling jobs. It’s about getting the best people to stay.\n\nAutomation and AI are here to help. They can make the hiring process faster and smarter. You don’t have to spend hours reading resumes anymore. The tools do it for you.\n\nUsing these tools means you can focus on the important part: talking to people. You can spend more time getting to know candidates. This helps you build a stronger team for the future.",
            "post_type": "blog",
            "is_published": True
        },
        {
            "slug": "direct-hire-roi",
            "title": "How Direct Hire Recruiting Saves Your Company Time and Hiring Costs",
            "content": "Are you tired of long hiring processes? Do budget overruns stress you out? Direct hire recruiting can be a game-changer. It offers speed, cost savings, and high-quality hires. Direct hire recruiting offers many benefits.\n\nIt cuts down the time it takes to find the right person. You won't have to waste weeks searching. Instead, you get someone ready to work right away.\n\nIt also saves you money in the long run. Bad hires are expensive. Direct hiring helps you avoid them by bringing in people who fit your company culture perfectly. It’s a win-win for everyone.",
            "post_type": "blog",
            "is_published": True
        },
        {
            "slug": "tech-staffing",
            "title": "Why Direct Hire Staffing Is the Best Solution for Hard-to-Fill IT Roles",
            "content": "Are you tired of seeing open IT jobs linger? It costs you money when these spots stay unfilled for too long. Finding folks with the right tech skills is tough right now.\n\nThat’s where direct hire staffing comes in. It’s the perfect fix for these hard-to-fill roles. You get access to a pool of talented people who are ready to work.\n\nWith direct hire staffing, you don’t just get anyone. You get someone who has been checked and verified. This means they have the skills you need and will fit right in with your team.",
            "post_type": "blog",
            "is_published": True
        },
        {
            "slug": "it-staffing-delays",
            "title": "How Can IT Staffing Services Help My Business Avoid Project Delays in 2025?",
            "content": "Every business leader understands the stress of project delays. A missed deadline can lead to budget overruns, strained client relationships, and a loss of competitive edge. As projects pile up, it becomes clear that having the right team is crucial.\n\nIT staffing services can help. They provide you with the tech experts you need, exactly when you need them. You won’t have to put projects on hold because you don’t have the right people.\n\nBy using these services, you can keep your projects on track. You’ll have peace of mind knowing you have the support you need to succeed in 2025.",
            "post_type": "blog",
            "is_published": True
        }
    ]

    # Case Studies Data
    case_studies = [
        {
            "slug": "employer-scaling",
            "title": "How a growing company improved hiring structure during team expansion",
            "content": "**Context**: A fast-growing professional services organization needed to double its head count across three key regional departments within six months.\n\n**Challenge**: The internal team was overwhelmed by noisy applications, resulting in slow hiring cycles and difficulty identifying key hires.\n\n**Approach**: NAYA Staffing deployed an RPO support model to streamline the resume screening process and assess candidates based on structured target criteria.\n\n**Outcome**: Successfully closed all open roles within 4.5 months, reducing average time-to-hire by 35% while increasing candidate retention.\n\n**Takeaway**: RPO support allows growing teams to maintain operational focus while scaling workforce capability smoothly.",
            "post_type": "case_study",
            "is_published": True
        },
        {
            "slug": "actuarial-services",
            "title": "How a specialist role was filled through stronger search precision",
            "content": "**Context**: An insurance provider needed a Lead Actuarial Pricing Analyst with highly specialized mathematical risk-modeling experience.\n\n**Challenge**: Standard applications yielded candidates who lacked key product-pricing experience and regulatory knowledge.\n\n**Approach**: NAYA Staffing leveraged its targeted Actuarial Services headhunting pipeline, directly matching active and passive specialists.\n\n**Outcome**: Sourced and placed a qualified Lead Analyst within 21 days who fit the modeling and product requirements perfectly.\n\n**Takeaway**: Technical and specialist recruitment depends on direct role precision and industry network access, not generic job boards.",
            "post_type": "case_study",
            "is_published": True
        },
        {
            "slug": "logistics-volume",
            "title": "How project-based hiring support reduced recruitment friction",
            "content": "**Context**: A logistics company opening a new distribution center required 40+ operational staff within a strict 30-day window.\n\n**Challenge**: Recruiting a high volume of screened staff locally on short notice created severe logistical bottlenecks.\n\n**Approach**: Established a turnkey contract staffing workflow with structured assessment days and standardized compliance onboarding.\n\n**Outcome**: Successfully placed all 40+ hires before launch date, achieving 100% operational launch readiness with zero staffing gaps.\n\n**Takeaway**: High-volume hiring is best supported by structured process frameworks that turn complex volume into simple, repeatable tasks.",
            "post_type": "case_study",
            "is_published": True
        },
        {
            "slug": "cybersecurity-engineer",
            "title": "How a candidate improved visibility through a smarter registration pathway",
            "content": "**Context**: A senior cybersecurity engineer was actively applying to public job boards but getting automated rejections due to noisy filters.\n\n**Challenge**: Their resume sat in passive databases, failing to showcase their specialized cloud security achievements to human recruiters.\n\n**Approach**: The candidate onboarded via NAYA's Register & Upload Resume platform, creating a structured candidate profile in our database.\n\n**Outcome**: Their profile was directly matched with three active employer searches, leading to two direct interviews and a premium job offer.\n\n**Takeaway**: Moving from public boards to a structured candidate network ensures your credentials reach active, relevant hiring managers.",
            "post_type": "case_study",
            "is_published": True
        },
        {
            "slug": "reverse-recruitment",
            "title": "How reverse recruitment helped a job seeker move beyond random applications",
            "content": "**Context**: A senior product manager wanted to switch from hospitality software to healthcare tech but faced difficulty bridging the gap.\n\n**Challenge**: Cold applications were ignored because their resume lacked direct medical software keywords.\n\n**Approach**: NAYA Staffing used the proactive Reverse Recruitment model, representing the candidate directly to digital health firms.\n\n**Outcome**: Successfully scheduled direct introductions with two CTOs, resulting in a custom role built around the candidate's transferrable skills.\n\n**Takeaway**: Reverse recruitment creates opportunity pathways by focusing on human representation, positioning, and direct matching.",
            "post_type": "case_study",
            "is_published": True
        },
        {
            "slug": "structured-journey",
            "title": "How a professional found stronger opportunity alignment through a structured platform journey",
            "content": "**Context**: An experienced administrative specialist felt stuck in contract cycles and wanted a permanent, growth-oriented role.\n\n**Challenge**: They lacked clear market feedback on their resume positioning and compensation expectations.\n\n**Approach**: Used NAYA's Career Advice and Professional Advantage plans to optimize their profile structure and outline a clear search strategy.\n\n**Outcome**: Identified and secured a permanent operations manager role within 45 days, achieving a 20% increase in base salary.\n\n**Takeaway**: Career advice and plan alignment help job seekers replace guesswork with structured market navigation and better results.",
            "post_type": "case_study",
            "is_published": True
        }
    ]

    all_posts = blogs + case_studies
    count = 0
    for p_data in all_posts:
        existing = db.query(Post).filter(Post.slug == p_data["slug"]).first()
        if not existing:
            post = Post(**p_data)
            db.add(post)
            count += 1
            
    db.commit()
    print(f"Successfully seeded {count} posts to the CMS database.")

def seed_users_and_jobs(db: Session):
    password_hash = get_password_hash("password123")

    # 1. Seed Admin
    admin_email = "admin@nayastaffing.com"
    admin_user = db.query(User).filter(User.email == admin_email).first()
    if not admin_user:
        admin_user = User(
            email=admin_email,
            hashed_password=password_hash,
            full_name="System Admin",
            role="admin",
            is_verified=True
        )
        db.add(admin_user)
        print(f"Seeded Admin User: {admin_email} / password123")

    # 2. Seed Employers
    employers = [
        {"email": "employer1@techcorp.com", "name": "Tech Corp HR"},
        {"email": "employer2@buildinc.com", "name": "Build Inc Recruiter"},
    ]
    emp_ids = []
    for emp in employers:
        user = db.query(User).filter(User.email == emp["email"]).first()
        if not user:
            user = User(
                email=emp["email"],
                hashed_password=password_hash,
                full_name=emp["name"],
                role="client",
                is_verified=True
            )
            db.add(user)
            db.flush() # get ID
            print(f"Seeded Employer: {emp['email']} / password123")
        emp_ids.append(user.id)

    # 3. Seed Job Seekers
    seekers = [
        {"email": "john.doe@example.com", "name": "John Doe", "title": "Software Engineer"},
        {"email": "jane.smith@example.com", "name": "Jane Smith", "title": "Project Manager"},
    ]
    seeker_ids = []
    for skr in seekers:
        user = db.query(User).filter(User.email == skr["email"]).first()
        if not user:
            user = User(
                email=skr["email"],
                hashed_password=password_hash,
                full_name=skr["name"],
                job_title=skr["title"],
                role="job_seeker",
                is_verified=True
            )
            db.add(user)
            db.flush()
            print(f"Seeded Job Seeker: {skr['email']} / password123")
        seeker_ids.append(user.id)

    db.commit()

    # 4. Employers Post Jobs
    jobs_data = [
        {
            "title": "Senior Frontend Developer",
            "country": "Remote",
            "work_type": "Full-time",
            "description": "Looking for a skilled React/Next.js developer to lead our frontend team.",
            "client_id": emp_ids[0],
            "is_approved": True
        },
        {
            "title": "Construction Project Manager",
            "country": "New York, NY",
            "work_type": "Contract",
            "description": "Experienced project manager needed for a 12-month commercial build.",
            "client_id": emp_ids[1],
            "is_approved": True
        }
    ]
    
    job_ids = []
    for j_data in jobs_data:
        existing_job = db.query(Job).filter(Job.title == j_data["title"], Job.client_id == j_data["client_id"]).first()
        if not existing_job:
            job = Job(**j_data)
            db.add(job)
            db.flush()
            job_ids.append(job.id)
            print(f"Seeded Job: {j_data['title']}")
        else:
            job_ids.append(existing_job.id)

    db.commit()

    # 5. Job Seeker Applies to Job
    if seeker_ids and job_ids:
        # John Doe applies to Frontend Dev
        app1_exists = db.query(Application).filter(Application.user_id == seeker_ids[0], Application.job_id == job_ids[0]).first()
        if not app1_exists:
            app1 = Application(user_id=seeker_ids[0], job_id=job_ids[0], status="applied")
            db.add(app1)
            print("Seeded Application: John Doe applied to Senior Frontend Developer")

        # Jane Smith applies to Project Manager
        app2_exists = db.query(Application).filter(Application.user_id == seeker_ids[1], Application.job_id == job_ids[1]).first()
        if not app2_exists:
            app2 = Application(user_id=seeker_ids[1], job_id=job_ids[1], status="reviewing")
            db.add(app2)
            print("Seeded Application: Jane Smith applied to Construction Project Manager")
            
    db.commit()

def main():
    db = SessionLocal()
    try:
        seed_cms(db)
        seed_users_and_jobs(db)
        print("All seeding completed successfully!")
    except Exception as e:
        print(f"An error occurred during seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
