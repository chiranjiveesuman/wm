"""add broadcasts table

Revision ID: 2a1b5c6d7e8f
Revises: 20e4eb603978
Create Date: 2026-07-18

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '2a1b5c6d7e8f'
down_revision: Union[str, None] = '20e4eb603978'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('broadcasts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('message_content', sa.Text(), nullable=True),
        sa.Column('template_id', sa.Integer(), sa.ForeignKey('templates.id'), nullable=True),
        sa.Column('channel', sa.String(length=50), nullable=True, server_default='whatsapp'),
        sa.Column('recipient_type', sa.String(length=50), nullable=True, server_default='all'),
        sa.Column('recipient_list', sa.JSON(), nullable=True),
        sa.Column('contact_list_id', sa.Integer(), nullable=True),
        sa.Column('scheduled_at', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True, server_default='draft'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default=sa.text('TRUE')),
        sa.Column('sent_count', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.Column('failed_count', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.Column('delivered_count', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.Column('read_count', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.Column('total_recipients', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.Column('variables', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_broadcasts_id'), 'broadcasts', ['id'], unique=False)
    op.create_index(op.f('ix_broadcasts_user_id'), 'broadcasts', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_broadcasts_user_id'), table_name='broadcasts')
    op.drop_index(op.f('ix_broadcasts_id'), table_name='broadcasts')
    op.drop_table('broadcasts')
