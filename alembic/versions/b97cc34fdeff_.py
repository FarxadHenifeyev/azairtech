"""create initial tables

Revision ID: b97cc34fdeff
Revises: 
Create Date: 2024-08-20 10:51:34.071828

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b97cc34fdeff'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_table(
        'admin',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('username', sa.String(80), unique=True, nullable=False),
        sa.Column('password', sa.String(120), nullable=False)
    )

    op.create_table(
        'article',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('title', sa.String(80), nullable=False),
        sa.Column('content', sa.String(120), nullable=False),
        sa.Column('title_az', sa.String(80), nullable=False),
        sa.Column('content_az', sa.String(120), nullable=False),
        sa.Column('date', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('img_url', sa.String(120), nullable=False)
    )

    op.create_table(
        'email_form_submission',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('email', sa.String(80), nullable=False)
    )

    op.create_table(
        'contact_form_submission',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(80), nullable=False),
        sa.Column('email', sa.String(80), nullable=False),
        sa.Column('phone', sa.String(80), nullable=False),
        sa.Column('subject', sa.String(80), nullable=False),
        sa.Column('message', sa.String(120), nullable=False)
    )

def downgrade():
    op.drop_table('contact_form_submission')
    op.drop_table('email_form_submission')
    op.drop_table('article')
    op.drop_table('admin')