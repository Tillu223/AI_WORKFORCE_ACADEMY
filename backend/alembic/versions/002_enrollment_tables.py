"""Create enrollment tables

Revision ID: 002
Revises: 001
Create Date: 2024-12-03

Phase 7.9.1: User Enrollment Management
Creates course_enrollment and learning_path_enrollment tables with:
- tenant_id for multi-tenant isolation
- status enum (enrolled, completed, dropped)
- timestamps (enrolled_at, completed_at, created_at, updated_at)
- unique constraints to prevent duplicate enrollments
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create enrollment tables."""

    # Create enrollment status enum type
    enrollment_status = sa.Enum(
        "enrolled", "completed", "dropped",
        name="enrollmentstatus",
        create_type=True
    )

    # Create course_enrollment table
    op.create_table(
        "course_enrollment",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("tenant_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("course_id", sa.Integer(), nullable=False),
        sa.Column("status", enrollment_status, nullable=False, server_default="enrolled"),
        sa.Column("enrolled_at", sa.DateTime(), nullable=False),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenant.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["course_id"], ["course.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "course_id", name="uq_user_course_enrollment"),
    )
    op.create_index(op.f("ix_course_enrollment_tenant_id"), "course_enrollment", ["tenant_id"])
    op.create_index(op.f("ix_course_enrollment_user_id"), "course_enrollment", ["user_id"])
    op.create_index(op.f("ix_course_enrollment_course_id"), "course_enrollment", ["course_id"])
    op.create_index(op.f("ix_course_enrollment_id"), "course_enrollment", ["id"])

    # Create learning_path_enrollment table
    op.create_table(
        "learning_path_enrollment",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("tenant_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("learning_path_id", sa.Integer(), nullable=False),
        sa.Column("status", enrollment_status, nullable=False, server_default="enrolled"),
        sa.Column("enrolled_at", sa.DateTime(), nullable=False),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenant.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["learning_path_id"], ["learning_path.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "learning_path_id", name="uq_user_learning_path_enrollment"),
    )
    op.create_index(op.f("ix_learning_path_enrollment_tenant_id"), "learning_path_enrollment", ["tenant_id"])
    op.create_index(op.f("ix_learning_path_enrollment_user_id"), "learning_path_enrollment", ["user_id"])
    op.create_index(op.f("ix_learning_path_enrollment_learning_path_id"), "learning_path_enrollment", ["learning_path_id"])
    op.create_index(op.f("ix_learning_path_enrollment_id"), "learning_path_enrollment", ["id"])


def downgrade() -> None:
    """Drop enrollment tables."""
    op.drop_index(op.f("ix_learning_path_enrollment_id"), table_name="learning_path_enrollment")
    op.drop_index(op.f("ix_learning_path_enrollment_learning_path_id"), table_name="learning_path_enrollment")
    op.drop_index(op.f("ix_learning_path_enrollment_user_id"), table_name="learning_path_enrollment")
    op.drop_index(op.f("ix_learning_path_enrollment_tenant_id"), table_name="learning_path_enrollment")
    op.drop_table("learning_path_enrollment")

    op.drop_index(op.f("ix_course_enrollment_id"), table_name="course_enrollment")
    op.drop_index(op.f("ix_course_enrollment_course_id"), table_name="course_enrollment")
    op.drop_index(op.f("ix_course_enrollment_user_id"), table_name="course_enrollment")
    op.drop_index(op.f("ix_course_enrollment_tenant_id"), table_name="course_enrollment")
    op.drop_table("course_enrollment")

    # Drop the enum type
    sa.Enum(name="enrollmentstatus").drop(op.get_bind(), checkfirst=True)
