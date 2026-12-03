"""Admin mentor oversight endpoints.

Phase 10D Implementation:
- All endpoints require admin role and authentication
- User/tenant identity derived from get_current_user dependency
- Tenant isolation enforced at all data access points
- Never trust client-supplied user_id or tenant_id
"""

from datetime import datetime
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.database import get_session
from app.models.user import User, Role, user_role
from app.models.mentor import MentorTrainee, MentorFeedback
from app.models.support import SupportRequest
from app.auth.dependencies import get_current_user, require_admin
from app.schemas.admin import MentorOverviewResponse

router = APIRouter(prefix="/admin/mentors", tags=["admin-mentors"])


@router.get("/overview", response_model=list[MentorOverviewResponse])
async def list_mentor_overview(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """List all mentors with activity statistics.

    Security: Requires admin role. Limited to same tenant.
    """
    tenant_id = current_user.tenant_id
    now = datetime.now()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    mentors_query = (
        select(User)
        .join(user_role, User.id == user_role.c.user_id)
        .join(Role, user_role.c.role_id == Role.id)
        .where(
            and_(
                User.tenant_id == tenant_id,
                Role.name == "mentor",
                Role.tenant_id == tenant_id,
            )
        )
        .distinct()
        .offset(skip)
        .limit(limit)
    )
    result = await session.execute(mentors_query)
    mentors = result.scalars().all()

    overview_list = []
    for mentor in mentors:
        active_trainees = await session.execute(
            select(func.count(MentorTrainee.id)).where(
                and_(
                    MentorTrainee.mentor_id == mentor.id,
                    MentorTrainee.tenant_id == tenant_id,
                    MentorTrainee.is_active == True,
                )
            )
        )
        feedback_this_month = await session.execute(
            select(func.count(MentorFeedback.id)).where(
                and_(
                    MentorFeedback.mentor_id == mentor.id,
                    MentorFeedback.tenant_id == tenant_id,
                    MentorFeedback.created_at >= start_of_month,
                )
            )
        )
        open_requests = await session.execute(
            select(func.count(SupportRequest.id)).where(
                and_(
                    SupportRequest.mentor_id == mentor.id,
                    SupportRequest.tenant_id == tenant_id,
                    SupportRequest.status.in_(["open", "in_progress"]),
                )
            )
        )

        overview_list.append(MentorOverviewResponse(
            id=mentor.id,
            full_name=mentor.full_name,
            email=mentor.email,
            tenant_id=tenant_id,
            avatar_url=mentor.avatar_url,
            active_trainees=active_trainees.scalar() or 0,
            pending_reviews=open_requests.scalar() or 0,
            feedback_given_this_month=feedback_this_month.scalar() or 0,
            last_active_at=mentor.last_login,
        ))

    return overview_list
