"""Support request model."""

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SupportRequestStatus(str, PyEnum):
    """Support request status enum."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class SupportRequestPriority(str, PyEnum):
    """Support request priority enum."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Status transition rules
ALLOWED_TRANSITIONS = {
    SupportRequestStatus.OPEN: [SupportRequestStatus.IN_PROGRESS, SupportRequestStatus.RESOLVED],
    SupportRequestStatus.IN_PROGRESS: [SupportRequestStatus.RESOLVED, SupportRequestStatus.OPEN],
    SupportRequestStatus.RESOLVED: [SupportRequestStatus.CLOSED, SupportRequestStatus.OPEN],
    SupportRequestStatus.CLOSED: [],  # Terminal state
}


class SupportRequest(Base):
    """Support request model."""

    __tablename__ = "support_request"

    id: Mapped[int] = mapped_column(primary_key=True)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), index=True)
    mentor_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True
    )
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), index=True)
    subject: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        Enum(SupportRequestStatus, name="supportrequeststatus", create_constraint=False, native_enum=False),
        default=SupportRequestStatus.OPEN,
        index=True
    )
    priority: Mapped[str] = mapped_column(
        Enum(SupportRequestPriority, name="supportrequestpriority", create_constraint=False, native_enum=False),
        default=SupportRequestPriority.MEDIUM
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    trainee: Mapped["User"] = relationship("User", foreign_keys=[trainee_id], lazy="joined")
    mentor: Mapped[Optional["User"]] = relationship("User", foreign_keys=[mentor_id], lazy="joined")
    tenant: Mapped["Tenant"] = relationship("Tenant", lazy="select")

    def __repr__(self) -> str:
        return f"<SupportRequest(id={self.id}, status={self.status})>"
