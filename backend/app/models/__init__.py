"""Database models."""

from app.models.user import User, Role, Permission, UserRole, RolePermission
from app.models.organization import Organization, Tenant
from app.models.learning import (
    LearningPath,
    Course,
    Module,
    Lesson,
    UserLearningPath,
)
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.models.assessment import Assessment, AssessmentQuestion, UserAssessment
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.models.chat import ChatSession, ChatMessage
from app.models.audit import AuditLog

__all__ = [
    "User",
    "Role",
    "Permission",
    "UserRole",
    "RolePermission",
    "Organization",
    "Tenant",
    "LearningPath",
    "Course",
    "Module",
    "Lesson",
    "UserLearningPath",
    "Document",
    "DocumentChunk",
    "DocumentEmbedding",
    "Assessment",
    "AssessmentQuestion",
    "UserAssessment",
    "Assignment",
    "UserAssignment",
    "AssignmentSubmission",
    "ChatSession",
    "ChatMessage",
    "AuditLog",
]
