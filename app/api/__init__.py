from fastapi import APIRouter
from app.api.endpoints import auth, users, jobs, admin, chatbot, inquiries, content

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(chatbot.router, prefix="/chat", tags=["chatbot"])
api_router.include_router(inquiries.router, prefix="/inquiries", tags=["inquiries"])
api_router.include_router(content.router, prefix="/admin/content", tags=["content"])
