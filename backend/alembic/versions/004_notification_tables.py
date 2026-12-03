"""Notification tables.

Revision ID: 004
Revises: 003
Create Date: 2026-12-03

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create notification type enum
    notification_type = sa.Enum(
        'assignment_created', 'assignment_due', 'assignment_graded',
        'assessment_available', 'assessment_graded',
        'course_enrolled', 'course_completed',
        'learning_path_enrolled', 'learning_path_completed',
        'chat_response', 'document_shared', 'system_announcement',
        'feedback_received', 'progress_milestone',
        name='notificationtype'
    )

    # Create notification priority enum
    notification_priority = sa.Enum(
        'low', 'medium', 'high', 'urgent',
        name='notificationpriority'
    )

    # Create notification table
    op.create_table(
        'notification',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('notification_type', notification_type, nullable=False, server_default='system_announcement'),
        sa.Column('priority', notification_priority, nullable=False, server_default='medium'),
        sa.Column('entity_type', sa.String(50), nullable=True),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('action_url', sa.String(500), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('read_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index('ix_notification_user_id', 'notification', ['user_id'])
    op.create_index('ix_notification_tenant_id', 'notification', ['tenant_id'])
    op.create_index('ix_notification_is_read', 'notification', ['is_read'])
    op.create_index('ix_notification_created_at', 'notification', ['created_at'])

    # Create notification_preference table
    op.create_table(
        'notification_preference',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('email_enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('email_assignments', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('email_assessments', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('email_courses', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('email_system', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('inapp_enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('inapp_assignments', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('inapp_assessments', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('inapp_courses', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('inapp_system', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('daily_digest', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('weekly_digest', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )

    # Create indexes
    op.create_index('ix_notification_preference_user_id', 'notification_preference', ['user_id'])
    op.create_index('ix_notification_preference_tenant_id', 'notification_preference', ['tenant_id'])


def downgrade() -> None:
    op.drop_index('ix_notification_preference_tenant_id', 'notification_preference')
    op.drop_index('ix_notification_preference_user_id', 'notification_preference')
    op.drop_table('notification_preference')

    op.drop_index('ix_notification_created_at', 'notification')
    op.drop_index('ix_notification_is_read', 'notification')
    op.drop_index('ix_notification_tenant_id', 'notification')
    op.drop_index('ix_notification_user_id', 'notification')
    op.drop_table('notification')

    # Drop enums
    sa.Enum(name='notificationpriority').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='notificationtype').drop(op.get_bind(), checkfirst=True)
