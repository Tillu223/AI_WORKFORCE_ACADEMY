"""Mentor services."""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.models.mentor import MentorTrainee, MentorFeedback
from app.models.user import User
from app.models.assignment import UserAssignment
from app.models.enrollment import CourseEnrollment, EnrollmentStatus
from app.models.audit import AuditLog
from app.repositories.mentor import MentorTraineeRepository, MentorFeedbackRepository
from app.schemas.mentor import FeedbackCreate, FeedbackUpdate, TraineeListItem, TraineeProgressResponse


class MentorService:
    """Service for mentor operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.trainee_repo = MentorTraineeRepository(session)
        self.feedback_repo = MentorFeedbackRepository(session)

    async def get_trainees(
        self, mentor_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[TraineeListItem]:
        """Get trainees assigned to mentor with progress summaries."""
        assignments = await self.trainee_repo.get_by_mentor_and_tenant(
            mentor_id, tenant_id, skip, limit
        )

        result = []
        for assignment in assignments:
            trainee = assignment.trainee
            if not trainee:
                continue

            courses_enrolled = await self.session.execute(
                select(func.count(CourseEnrollment.id)).where(
                    and_(
                        CourseEnrollment.user_id == trainee.id,
                        CourseEnrollment.tenant_id == tenant_id,
                    )
                )
            )
            courses_completed = await self.session.execute(
                select(func.count(CourseEnrollment.id)).where(
                    and_(
                        CourseEnrollment.user_id == trainee.id,
                        CourseEnrollment.tenant_id == tenant_id,
                        CourseEnrollment.status == EnrollmentStatus.COMPLETED,
                    )
                )
            )
            assignments_pending = await self.session.execute(
                select(func.count(UserAssignment.id)).where(
                    and_(
                        UserAssignment.user_id == trainee.id,
                        UserAssignment.tenant_id == tenant_id,
                        UserAssignment.is_submitted == False,
                    )
                )
            )

            result.append(TraineeListItem(
                id=trainee.id,
                full_name=trainee.full_name,
                email=trainee.email,
                avatar_url=trainee.avatar_url,
                courses_enrolled=courses_enrolled.scalar() or 0,
                courses_completed=courses_completed.scalar() or 0,
                assignments_pending=assignments_pending.scalar() or 0,
                last_active_at=trainee.last_login,
            ))

        return result

    async def get_trainee_progress(
        self, mentor_id: int, trainee_id: int, tenant_id: int
    ) -> Optional[TraineeProgressResponse]:
        """Get detailed progress for a specific trainee."""
        is_mentor = await self.trainee_repo.is_mentor_of_trainee(mentor_id, trainee_id, tenant_id)
        if not is_mentor:
            return None

        trainee = await self.session.execute(
            select(User).where(
                and_(User.id == trainee_id, User.tenant_id == tenant_id)
            )
        )
        trainee = trainee.scalars().first()
        if not trainee:
            return None

        courses_enrolled = await self.session.execute(
            select(func.count(CourseEnrollment.id)).where(
                and_(
                    CourseEnrollment.user_id == trainee_id,
                    CourseEnrollment.tenant_id == tenant_id,
                )
            )
        )
        courses_completed = await self.session.execute(
            select(func.count(CourseEnrollment.id)).where(
                and_(
                    CourseEnrollment.user_id == trainee_id,
                    CourseEnrollment.tenant_id == tenant_id,
                    CourseEnrollment.status == EnrollmentStatus.COMPLETED,
                )
            )
        )
        assignments_pending = await self.session.execute(
            select(func.count(UserAssignment.id)).where(
                and_(
                    UserAssignment.user_id == trainee_id,
                    UserAssignment.tenant_id == tenant_id,
                    UserAssignment.is_submitted == False,
                )
            )
        )
        assignments_completed = await self.session.execute(
            select(func.count(UserAssignment.id)).where(
                and_(
                    UserAssignment.user_id == trainee_id,
                    UserAssignment.tenant_id == tenant_id,
                    UserAssignment.is_graded == True,
                )
            )
        )
        avg_score = await self.session.execute(
            select(func.avg(UserAssignment.score)).where(
                and_(
                    UserAssignment.user_id == trainee_id,
                    UserAssignment.tenant_id == tenant_id,
                    UserAssignment.is_graded == True,
                    UserAssignment.score.isnot(None),
                )
            )
        )

        return TraineeProgressResponse(
            trainee_id=trainee_id,
            tenant_id=tenant_id,
            full_name=trainee.full_name,
            email=trainee.email,
            courses_enrolled=courses_enrolled.scalar() or 0,
            courses_completed=courses_completed.scalar() or 0,
            assignments_pending=assignments_pending.scalar() or 0,
            assignments_completed=assignments_completed.scalar() or 0,
            assessments_taken=0,
            average_score=avg_score.scalar(),
            last_active_at=trainee.last_login,
        )

    async def get_feedback(
        self, mentor_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[MentorFeedback]:
        """Get feedback given by mentor."""
        return await self.feedback_repo.get_by_mentor_and_tenant(
            mentor_id, tenant_id, skip, limit
        )

    async def create_feedback(
        self, mentor_id: int, tenant_id: int, data: FeedbackCreate
    ) -> Optional[MentorFeedback]:
        """Create new feedback for a trainee."""
        is_mentor = await self.trainee_repo.is_mentor_of_trainee(
            mentor_id, data.trainee_id, tenant_id
        )
        if not is_mentor:
            return None

        feedback = await self.feedback_repo.create({
            "mentor_id": mentor_id,
            "trainee_id": data.trainee_id,
            "tenant_id": tenant_id,
            "feedback_type": data.feedback_type,
            "content": data.content,
            "is_private": data.is_private,
        })

        audit = AuditLog(
            user_id=mentor_id,
            tenant_id=tenant_id,
            action="feedback.create",
            resource_type="mentor_feedback",
            resource_id=str(feedback.id),
        )
        self.session.add(audit)
        await self.session.commit()

        return feedback

    async def update_feedback(
        self, mentor_id: int, tenant_id: int, feedback_id: int, data: FeedbackUpdate
    ) -> Optional[MentorFeedback]:
        """Update existing feedback."""
        feedback = await self.feedback_repo.get_by_id_and_tenant(feedback_id, tenant_id)
        if not feedback or feedback.mentor_id != mentor_id:
            return None

        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in update_data.items():
            setattr(feedback, field, value)
        feedback.updated_at = datetime.utcnow()

        audit = AuditLog(
            user_id=mentor_id,
            tenant_id=tenant_id,
            action="feedback.update",
            resource_type="mentor_feedback",
            resource_id=str(feedback.id),
        )
        self.session.add(audit)
        await self.session.commit()
        await self.session.refresh(feedback)

        return feedback

    async def get_active_trainee_ids(self, mentor_id: int, tenant_id: int) -> List[int]:
        """Get IDs of active trainees for a mentor."""
        return await self.trainee_repo.get_active_trainee_ids(mentor_id, tenant_id)

    async def is_mentor_of_trainee(
        self, mentor_id: int, trainee_id: int, tenant_id: int
    ) -> bool:
        """Check if mentor is assigned to trainee."""
        return await self.trainee_repo.is_mentor_of_trainee(mentor_id, trainee_id, tenant_id)
