"""Support request services."""

from typing import List, Optional, Tuple
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.support import SupportRequest, SupportRequestStatus, ALLOWED_TRANSITIONS
from app.models.audit import AuditLog
from app.repositories.support import SupportRequestRepository
from app.repositories.mentor import MentorTraineeRepository
from app.schemas.support import SupportRequestCreate


class SupportService:
    """Service for support request operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.support_repo = SupportRequestRepository(session)
        self.trainee_repo = MentorTraineeRepository(session)

    async def get_mentor_requests(
        self, mentor_id: int, tenant_id: int, trainee_ids: List[int], skip: int = 0, limit: int = 100
    ) -> List[SupportRequest]:
        """Get support requests for mentor's trainees."""
        return await self.support_repo.get_by_mentor_and_tenant(
            mentor_id, tenant_id, trainee_ids, skip, limit
        )

    async def get_trainee_requests(
        self, trainee_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[SupportRequest]:
        """Get support requests created by trainee."""
        return await self.support_repo.get_by_trainee_and_tenant(
            trainee_id, tenant_id, skip, limit
        )

    async def create_request(
        self, trainee_id: int, tenant_id: int, data: SupportRequestCreate
    ) -> SupportRequest:
        """Create new support request with auto-assignment."""
        mentor_assignments = await self.trainee_repo.get_by_trainee_and_tenant(
            trainee_id, tenant_id, active_only=True
        )

        mentor_id = None
        if len(mentor_assignments) == 1:
            mentor_id = mentor_assignments[0].mentor_id

        request = await self.support_repo.create({
            "trainee_id": trainee_id,
            "mentor_id": mentor_id,
            "tenant_id": tenant_id,
            "subject": data.subject,
            "content": data.content,
            "priority": data.priority,
            "status": SupportRequestStatus.OPEN.value,
        })

        audit = AuditLog(
            user_id=trainee_id,
            tenant_id=tenant_id,
            action="support_request.create",
            resource_type="support_request",
            resource_id=str(request.id),
        )
        self.session.add(audit)
        await self.session.commit()

        return request

    async def update_status_mentor(
        self, mentor_id: int, tenant_id: int, request_id: int, new_status: str, trainee_ids: List[int]
    ) -> Tuple[Optional[SupportRequest], Optional[str]]:
        """Update support request status (mentor operation)."""
        request = await self.support_repo.get_by_id_and_tenant(request_id, tenant_id)
        if not request:
            return None, "not_found"

        if request.trainee_id not in trainee_ids:
            return None, "not_assigned"

        current_status = SupportRequestStatus(request.status)
        try:
            target_status = SupportRequestStatus(new_status)
        except ValueError:
            return None, "invalid_status"

        if target_status not in ALLOWED_TRANSITIONS.get(current_status, []):
            return None, "invalid_transition"

        request.status = target_status.value
        request.updated_at = datetime.utcnow()

        if target_status == SupportRequestStatus.RESOLVED:
            request.resolved_at = datetime.utcnow()
        elif target_status == SupportRequestStatus.OPEN:
            request.resolved_at = None

        if request.mentor_id is None:
            request.mentor_id = mentor_id

        audit = AuditLog(
            user_id=mentor_id,
            tenant_id=tenant_id,
            action=f"support_request.status.{new_status}",
            resource_type="support_request",
            resource_id=str(request.id),
        )
        self.session.add(audit)
        await self.session.commit()
        await self.session.refresh(request)

        return request, None

    async def update_status_trainee(
        self, trainee_id: int, tenant_id: int, request_id: int, new_status: str
    ) -> Tuple[Optional[SupportRequest], Optional[str]]:
        """Update support request status (trainee reopen operation)."""
        request = await self.support_repo.get_by_id_and_tenant(request_id, tenant_id)
        if not request:
            return None, "not_found"

        if request.trainee_id != trainee_id:
            return None, "not_owner"

        if new_status != "open":
            return None, "trainee_can_only_reopen"

        if request.status != SupportRequestStatus.RESOLVED.value:
            return None, "can_only_reopen_resolved"

        request.status = SupportRequestStatus.OPEN.value
        request.resolved_at = None
        request.updated_at = datetime.utcnow()

        audit = AuditLog(
            user_id=trainee_id,
            tenant_id=tenant_id,
            action="support_request.reopen",
            resource_type="support_request",
            resource_id=str(request.id),
        )
        self.session.add(audit)
        await self.session.commit()
        await self.session.refresh(request)

        return request, None
