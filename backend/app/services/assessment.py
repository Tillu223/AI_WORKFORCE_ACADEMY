"""Assessment service."""

from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.assessment import Assessment, AssessmentQuestion, UserAssessment
from app.repositories.assessment import (
    AssessmentRepository,
    AssessmentQuestionRepository,
    UserAssessmentRepository,
)


class AssessmentService:
    """Service for assessment operations."""

    def __init__(self, session: AsyncSession):
        """Initialize service."""
        self.session = session
        self.assessment_repo = AssessmentRepository(session)
        self.question_repo = AssessmentQuestionRepository(session)
        self.user_assessment_repo = UserAssessmentRepository(session)

    async def create_assessment(
        self,
        course_id: int,
        title: str,
        description: Optional[str],
        passing_score: float,
        total_points: int,
        time_limit_minutes: Optional[int] = None,
    ) -> Assessment:
        """Create a new assessment."""
        assessment_data = {
            "course_id": course_id,
            "title": title,
            "description": description,
            "passing_score": passing_score,
            "total_points": total_points,
            "time_limit_minutes": time_limit_minutes,
            "is_published": False,
        }
        return await self.assessment_repo.create(assessment_data)

    async def get_assessment(self, assessment_id: int) -> Optional[Assessment]:
        """Get assessment with questions."""
        return await self.assessment_repo.get_with_questions(assessment_id)

    async def list_assessments(
        self, course_id: int, skip: int = 0, limit: int = 100
    ):
        """List assessments in a course."""
        return await self.assessment_repo.get_by_course(course_id, skip, limit)

    async def get_published_assessments(
        self, course_id: int, skip: int = 0, limit: int = 100
    ):
        """Get published assessments."""
        return await self.assessment_repo.get_published(course_id, skip, limit)

    async def update_assessment(
        self, assessment_id: int, **kwargs
    ) -> Optional[Assessment]:
        """Update assessment."""
        return await self.assessment_repo.update(assessment_id, kwargs)

    async def publish_assessment(self, assessment_id: int) -> Optional[Assessment]:
        """Publish an assessment."""
        return await self.assessment_repo.update(assessment_id, {"is_published": True})

    async def delete_assessment(self, assessment_id: int) -> bool:
        """Delete assessment."""
        return await self.assessment_repo.delete(assessment_id)

    async def add_question(
        self,
        assessment_id: int,
        question_text: str,
        question_type: str,
        correct_answer: str,
        points: int,
        options: Optional[list[str]] = None,
        order: int = 1,
    ) -> AssessmentQuestion:
        """Add a question to assessment."""
        question_data = {
            "assessment_id": assessment_id,
            "question_text": question_text,
            "question_type": question_type,
            "correct_answer": correct_answer,
            "points": points,
            "options": options,
            "order": order,
        }
        return await self.question_repo.create(question_data)

    async def get_assessment_questions(self, assessment_id: int):
        """Get all questions for an assessment."""
        return await self.question_repo.get_by_assessment(assessment_id)

    async def start_assessment(
        self, user_id: int, assessment_id: int
    ) -> UserAssessment:
        """Start assessment attempt for user."""
        assessment = await self.get_assessment(assessment_id)
        existing = await self.user_assessment_repo.get_by_user_assessment(
            user_id, assessment_id
        )
        if not existing:
            attempt_data = {
                "user_id": user_id,
                "assessment_id": assessment_id,
                "tenant_id": assessment.tenant_id,
                "score": 0,
                "max_score": assessment.total_questions * 10,
                "percentage": 0.0,
                "is_passed": False,
                "started_at": datetime.utcnow(),
            }
            return await self.user_assessment_repo.create(attempt_data)
        else:
            return await self.user_assessment_repo.update(
                existing.id,
                {
                    "started_at": datetime.utcnow(),
                    "completed_at": None,
                    "score": 0,
                    "percentage": 0.0,
                    "is_passed": False,
                },
            )

    async def submit_assessment(
        self, user_id: int, assessment_id: int, answers: dict
    ) -> UserAssessment:
        """Submit assessment and calculate score."""
        user_assessment = await self.user_assessment_repo.get_by_user_assessment(
            user_id, assessment_id
        )
        if not user_assessment:
            raise ValueError("Assessment attempt not found")

        assessment = await self.get_assessment(assessment_id)
        questions = await self.get_assessment_questions(assessment_id)

        score = 0
        for question in questions:
            question_id = str(question.id)
            if question_id in answers:
                if answers[question_id] == question.correct_answer:
                    score += question.points

        max_score = sum(q.points for q in questions) if questions else 0
        percentage = (score / max_score * 100) if max_score > 0 else 0.0
        passed = percentage >= assessment.passing_score

        updated = await self.user_assessment_repo.update(
            user_assessment.id,
            {
                "score": score,
                "max_score": max_score,
                "percentage": percentage,
                "is_passed": passed,
                "completed_at": datetime.utcnow(),
            },
        )
        return updated

    async def get_user_results(
        self, user_id: int, assessment_id: int
    ) -> Optional[UserAssessment]:
        """Get user's assessment results."""
        return await self.user_assessment_repo.get_by_user_assessment(
            user_id, assessment_id
        )

    async def get_user_passed(self, user_id: int, skip: int = 0, limit: int = 100):
        """Get assessments passed by user."""
        return await self.user_assessment_repo.get_passed(user_id, skip, limit)

    async def get_user_failed(self, user_id: int, skip: int = 0, limit: int = 100):
        """Get assessments failed by user."""
        return await self.user_assessment_repo.get_failed(user_id, skip, limit)
