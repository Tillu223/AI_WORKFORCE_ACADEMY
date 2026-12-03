"""Assessment repositories."""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models.assessment import Assessment, AssessmentQuestion, UserAssessment
from app.repositories.base import BaseRepository


class AssessmentRepository(BaseRepository[Assessment]):
    """Repository for assessments."""

    def __init__(self, session: AsyncSession):
        """Initialize assessment repository."""
        super().__init__(session, Assessment)

    async def get_by_course(self, course_id: int, skip: int = 0, limit: int = 100):
        """Get assessments in a course."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.course_id == course_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_published(self, course_id: int, skip: int = 0, limit: int = 100):
        """Get published assessments."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.course_id == course_id)
            .where(self.model.is_published == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_questions(self, assessment_id: int):
        """Get assessment with questions."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.id == assessment_id)
            .options(joinedload(self.model.questions))
        )
        return result.scalars().unique().first()


class AssessmentQuestionRepository(BaseRepository[AssessmentQuestion]):
    """Repository for assessment questions."""

    def __init__(self, session: AsyncSession):
        """Initialize question repository."""
        super().__init__(session, AssessmentQuestion)

    async def get_by_assessment(
        self, assessment_id: int, skip: int = 0, limit: int = 1000
    ):
        """Get questions in an assessment."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.assessment_id == assessment_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class UserAssessmentRepository(BaseRepository[UserAssessment]):
    """Repository for user assessments."""

    def __init__(self, session: AsyncSession):
        """Initialize user assessment repository."""
        super().__init__(session, UserAssessment)

    async def get_by_user_assessment(
        self, user_id: int, assessment_id: int
    ) -> Optional[UserAssessment]:
        """Get user's assessment record."""
        result = await self.session.execute(
            select(self.model).where(
                (self.model.user_id == user_id)
                & (self.model.assessment_id == assessment_id)
            )
        )
        return result.scalars().first()

    async def get_user_attempts(self, user_id: int, assessment_id: int) -> int:
        """Get number of attempts by user."""
        result = await self.session.execute(
            select(self.model).where(
                (self.model.user_id == user_id)
                & (self.model.assessment_id == assessment_id)
            )
        )
        records = result.scalars().all()
        return len(records)

    async def get_passed(self, user_id: int, skip: int = 0, limit: int = 100):
        """Get passed assessments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.passed == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_failed(self, user_id: int, skip: int = 0, limit: int = 100):
        """Get failed assessments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.passed == False)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    # Phase 7.9.3: Assessment Results History
    async def get_user_assessment_attempts(
        self, user_id: int, assessment_id: int
    ) -> list:
        """Get all attempts by user for an assessment (for history)."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.assessment_id == assessment_id)
            .order_by(self.model.started_at.desc())
        )
        return result.scalars().all()

    async def get_user_all_assessments(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> list:
        """Get all assessment attempts for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.tenant_id == tenant_id)
            .order_by(self.model.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
