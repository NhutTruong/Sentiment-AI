"""Add user profile fields

Revision ID: 0003_add_user_profile_fields
Revises: 0002_add_is_admin
Create Date: 2025-11-27 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql
import os

# revision identifiers, used by Alembic.
revision = '0003_add_user_profile_fields'
down_revision = '0002_add_is_admin'
branch_labels = None
depends_on = None


def upgrade():
    # Add profile fields to users table
    # Check if using SQL Server
    use_sql_server = os.environ.get("USE_SQL_SERVER", "true").lower() in ("true", "1", "yes")
    
    if use_sql_server:
        # For SQL Server, use NVARCHAR for Unicode
        op.add_column('users', sa.Column('full_name', sa.Unicode(255), nullable=True))
    else:
        op.add_column('users', sa.Column('full_name', sa.String(255), nullable=True))
    
    op.add_column('users', sa.Column('phone', sa.String(20), nullable=True))
    op.add_column('users', sa.Column('avatar_url', sa.String(500), nullable=True))
    op.add_column('users', sa.Column('email_verified', sa.Boolean(), nullable=True, server_default=sa.text('0')))
    op.add_column('users', sa.Column('verification_token', sa.String(100), nullable=True))
    op.add_column('users', sa.Column('last_login', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('password_changed_at', sa.DateTime(timezone=True), nullable=True))
    
    # Set default for email_verified (only if needed)
    try:
        op.execute("UPDATE users SET email_verified = 0 WHERE email_verified IS NULL")
    except:
        # If update fails, it's okay - server_default will handle it
        pass


def downgrade():
    # Remove profile fields
    op.drop_column('users', 'password_changed_at')
    op.drop_column('users', 'last_login')
    op.drop_column('users', 'verification_token')
    op.drop_column('users', 'email_verified')
    op.drop_column('users', 'avatar_url')
    op.drop_column('users', 'phone')
    op.drop_column('users', 'full_name')

