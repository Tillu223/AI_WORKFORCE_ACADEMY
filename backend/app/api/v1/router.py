"""API v1 router setup."""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, learning, assessments, assignments, documents, chat, enrollments, progress, notifications, mentors, support_requests, organizations, admin_mentors

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(learning.router)
api_router.include_router(assessments.router)
api_router.include_router(assignments.router)
api_router.include_router(documents.router)
api_router.include_router(chat.router)
api_router.include_router(enrollments.router)
api_router.include_router(progress.router)
api_router.include_router(notifications.router)
api_router.include_router(mentors.router)
api_router.include_router(support_requests.router)
api_router.include_router(organizations.router)
api_router.include_router(admin_mentors.router)
