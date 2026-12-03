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
from app.models.enrollment import CourseEnrollment, LearningPathEnrollment, EnrollmentStatus
from app.models.progress import LessonProgress
from app.models.notification import Notification, NotificationPreference, NotificationType, NotificationPriority
from app.models.mentor import MentorTrainee, MentorFeedback, FeedbackType
from app.models.support import SupportRequest, SupportRequestStatus, SupportRequestPriority, ALLOWED_TRANSITIONS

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
    "CourseEnrollment",
    "LearningPathEnrollment",
    "EnrollmentStatus",
    "LessonProgress",
    "Notification",
    "NotificationPreference",
    "NotificationType",
    "NotificationPriority",
    "MentorTrainee",
    "MentorFeedback",
    "FeedbackType",
    "SupportRequest",
    "SupportRequestStatus",
    "SupportRequestPriority",
    "ALLOWED_TRANSITIONS",
]
