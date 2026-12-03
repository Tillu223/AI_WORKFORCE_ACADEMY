"""Mentor and support request tables.

Revision ID: 005
Revises: 004
Create Date: 2026-12-03

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create mentor_trainee table
    op.create_table(
        'mentor_trainee',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('mentor_id', sa.Integer(), nullable=False),
        sa.Column('trainee_id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('assigned_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('deactivated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['mentor_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['trainee_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('mentor_id', 'trainee_id', name='uq_mentor_trainee')
    )
    op.create_index('ix_mentor_trainee_mentor_id', 'mentor_trainee', ['mentor_id'])
    op.create_index('ix_mentor_trainee_trainee_id', 'mentor_trainee', ['trainee_id'])
    op.create_index('ix_mentor_trainee_tenant_id', 'mentor_trainee', ['tenant_id'])

    # Create feedback_type enum
    feedback_type_enum = sa.Enum(
        'general', 'assignment', 'assessment', 'progress',
        name='feedbacktype'
    )

    # Create mentor_feedback table
    op.create_table(
        'mentor_feedback',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('mentor_id', sa.Integer(), nullable=False),
        sa.Column('trainee_id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('feedback_type', feedback_type_enum, nullable=False, server_default='general'),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_private', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['mentor_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['trainee_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_mentor_feedback_mentor_id', 'mentor_feedback', ['mentor_id'])
    op.create_index('ix_mentor_feedback_trainee_id', 'mentor_feedback', ['trainee_id'])
    op.create_index('ix_mentor_feedback_tenant_id', 'mentor_feedback', ['tenant_id'])
    op.create_index('ix_mentor_feedback_created_at', 'mentor_feedback', ['created_at'])

    # Create support_request_status enum
    support_status_enum = sa.Enum(
        'open', 'in_progress', 'resolved', 'closed',
        name='supportrequeststatus'
    )

    # Create support_request_priority enum
    support_priority_enum = sa.Enum(
        'low', 'medium', 'high',
        name='supportrequestpriority'
    )

    # Create support_request table
    op.create_table(
        'support_request',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('trainee_id', sa.Integer(), nullable=False),
        sa.Column('mentor_id', sa.Integer(), nullable=True),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('subject', sa.String(255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('status', support_status_enum, nullable=False, server_default='open'),
        sa.Column('priority', support_priority_enum, nullable=False, server_default='medium'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['trainee_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['mentor_id'], ['user.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_support_request_trainee_id', 'support_request', ['trainee_id'])
    op.create_index('ix_support_request_mentor_id', 'support_request', ['mentor_id'])
    op.create_index('ix_support_request_tenant_id', 'support_request', ['tenant_id'])
    op.create_index('ix_support_request_status', 'support_request', ['status'])
    op.create_index('ix_support_request_created_at', 'support_request', ['created_at'])


def downgrade() -> None:
    # Drop support_request
    op.drop_index('ix_support_request_created_at', 'support_request')
    op.drop_index('ix_support_request_status', 'support_request')
    op.drop_index('ix_support_request_tenant_id', 'support_request')
    op.drop_index('ix_support_request_mentor_id', 'support_request')
    op.drop_index('ix_support_request_trainee_id', 'support_request')
    op.drop_table('support_request')

    # Drop mentor_feedback
    op.drop_index('ix_mentor_feedback_created_at', 'mentor_feedback')
    op.drop_index('ix_mentor_feedback_tenant_id', 'mentor_feedback')
    op.drop_index('ix_mentor_feedback_trainee_id', 'mentor_feedback')
    op.drop_index('ix_mentor_feedback_mentor_id', 'mentor_feedback')
    op.drop_table('mentor_feedback')

    # Drop mentor_trainee
    op.drop_index('ix_mentor_trainee_tenant_id', 'mentor_trainee')
    op.drop_index('ix_mentor_trainee_trainee_id', 'mentor_trainee')
    op.drop_index('ix_mentor_trainee_mentor_id', 'mentor_trainee')
    op.drop_table('mentor_trainee')

    # Drop enums
    sa.Enum(name='supportrequestpriority').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='supportrequeststatus').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='feedbacktype').drop(op.get_bind(), checkfirst=True)
