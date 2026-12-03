"""Assessments endpoints.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- User/tenant identity derived from get_current_user dependency
- Admin/instructor role required for assessment management
- Tenant isolation enforced at all data access points
- Never trust client-supplied user_id or tenant_id
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.services.assessment import AssessmentService
from app.repositories.assessment import AssessmentRepository
from app.schemas.assessment import (
    AssessmentCreate,
    AssessmentUpdate,
    AssessmentResponse,
    AssessmentQuestionCreate,
    AssessmentQuestionResponse,
    AssessmentSubmitRequest,
    AssessmentResultResponse,
    UserAssessmentResponse,
)
from app.schemas.progress import MyAssessmentResultResponse

router = APIRouter(prefix="/assessments", tags=["assessments"])


def require_instructor(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has instructor or admin role for assessment management."""
    allowed_roles = ("admin", "instructor", "mentor")
    has_role = any(role.name in allowed_roles for role in current_user.roles)
    if not has_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Instructor or Admin role required for this operation",
        )
    return current_user


@router.get("", response_model=list[AssessmentResponse])
async def list_assessments(
    course_id: int = Query(..., description="Course ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List assessments in a course.

    Security: Requires authentication. Tenant isolation enforced via course.
    """
    service = AssessmentService(session)

    # Verify course belongs to user's tenant via first assessment check
    assessments = await service.list_assessments(course_id, skip, limit)

    # Filter to only return assessments from user's tenant
    return [a for a in assessments if a.tenant_id == current_user.tenant_id]


@router.post("", response_model=AssessmentResponse)
async def create_assessment(
    assessment: AssessmentCreate,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Create a new assessment.

    Security: Requires instructor/admin role. Tenant ID derived from JWT.
    """
    service = AssessmentService(session)
    return await service.create_assessment(
        course_id=assessment.course_id,
        title=assessment.title,
        description=assessment.description,
        passing_score=assessment.passing_score,
        total_points=assessment.total_points,
        time_limit_minutes=assessment.time_limit_minutes,
        tenant_id=current_user.tenant_id,
    )


@router.get("/{assessment_id}", response_model=AssessmentResponse)
async def get_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get assessment details.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = AssessmentService(session)
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Tenant isolation
    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )
    return assessment


@router.post("/{assessment_id}/start", response_model=UserAssessmentResponse)
async def start_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Start assessment attempt.

    Security: User identity is derived from the authenticated JWT token.
    Users can only start assessments for themselves.
    """
    service = AssessmentService(session)
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Tenant isolation: verify assessment belongs to user's tenant
    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    return await service.start_assessment(current_user.id, assessment_id)


@router.post("/{assessment_id}/submit", response_model=AssessmentResultResponse)
async def submit_assessment(
    assessment_id: int,
    request: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Submit assessment.

    Security: User identity is derived from the authenticated JWT token.
    Users can only submit assessments for themselves.
    """
    service = AssessmentService(session)
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Tenant isolation: verify assessment belongs to user's tenant
    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    try:
        result = await service.submit_assessment(
            current_user.id, assessment_id, request.answers
        )
        return AssessmentResultResponse(
            user_id=result.user_id,
            assessment_id=assessment_id,
            score=result.score,
            passed=result.is_passed,
            total_points=result.max_score,
            completed_at=result.completed_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{assessment_id}/results", response_model=UserAssessmentResponse)
async def get_assessment_results(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get user's assessment results.

    Security: User identity is derived from the authenticated JWT token.
    Users can only view their own assessment results.
    """
    service = AssessmentService(session)

    # First verify the assessment exists and belongs to user's tenant
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Tenant isolation
    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    result = await service.get_user_results(current_user.id, assessment_id)
    if not result:
        raise HTTPException(status_code=404, detail="Assessment result not found")
    return result


@router.put("/{assessment_id}", response_model=AssessmentResponse)
async def update_assessment(
    assessment_id: int,
    update_data: AssessmentUpdate,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Update assessment.

    Security: Requires instructor/admin role. Can only update own tenant's assessments.
    """
    service = AssessmentService(session)

    # Verify tenant isolation first
    existing = await service.get_assessment(assessment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assessment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    assessment = await service.update_assessment(
        assessment_id, **update_data.dict(exclude_unset=True)
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.post("/{assessment_id}/publish", response_model=AssessmentResponse)
async def publish_assessment(
    assessment_id: int,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Publish an assessment.

    Security: Requires instructor/admin role. Can only publish own tenant's assessments.
    """
    service = AssessmentService(session)

    # Verify tenant isolation first
    existing = await service.get_assessment(assessment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assessment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    assessment = await service.publish_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.delete("/{assessment_id}")
async def delete_assessment(
    assessment_id: int,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Delete assessment.

    Security: Requires instructor/admin role. Can only delete own tenant's assessments.
    """
    service = AssessmentService(session)

    # Verify tenant isolation first
    existing = await service.get_assessment(assessment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assessment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    success = await service.delete_assessment(assessment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return {"message": "Assessment deleted"}


@router.post("/{assessment_id}/questions", response_model=AssessmentQuestionResponse)
async def add_assessment_question(
    assessment_id: int,
    question: AssessmentQuestionCreate,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Add a question to assessment.

    Security: Requires instructor/admin role. Can only add to own tenant's assessments.
    """
    service = AssessmentService(session)
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Tenant isolation
    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    return await service.add_question(
        assessment_id=assessment_id,
        question_text=question.question_text,
        question_type=question.question_type,
        correct_answer=question.correct_answer,
        points=question.points,
        options=question.options,
        order=question.order,
    )


# Phase 7.9.3: Assessment Results History
@router.get("/me/results", response_model=list[MyAssessmentResultResponse])
async def get_my_assessment_results(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get authenticated user's assessment results history.

    Security: User identity is derived from the authenticated JWT token.
    Users can only view their own assessment results.
    """
    service = AssessmentService(session)
    return await service.get_user_assessment_history(current_user, skip, limit)


@router.get("/{assessment_id}/me/history", response_model=MyAssessmentResultResponse)
async def get_my_assessment_history(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get authenticated user's attempts history for a specific assessment.

    Security: User identity is derived from the authenticated JWT token.
    Users can only view their own assessment results.
    """
    service = AssessmentService(session)
    assessment = await service.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    if assessment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assessment belongs to different tenant",
        )

    result = await service.get_user_assessment_attempt_history(
        current_user, assessment_id
    )
    if not result:
        raise HTTPException(
            status_code=404,
            detail="No attempts found for this assessment"
        )
    return result
