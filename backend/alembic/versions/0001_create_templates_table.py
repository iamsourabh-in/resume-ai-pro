"""create templates table

Revision ID: 0001_create_templates_table
Revises: 
Create Date: 2025-09-16
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_create_templates_table'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'templates',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('html', sa.Text(), nullable=False),
        sa.Column('css', sa.Text(), nullable=True),
    )


def downgrade():
    op.drop_table('templates')
