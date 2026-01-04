"""
Alembic migration script for ProductSnapshot table
Run this with: alembic revision --autogenerate -m "add_product_snapshots"
Or create manually with: alembic revision -m "add_product_snapshots"
"""

# This is a reference migration file
# In production, use Alembic to generate migrations

"""
# Migration content for ProductSnapshot table

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql, postgresql, sqlite

def upgrade():
    op.create_table(
        'product_snapshots',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('product_url', sa.String(length=500), nullable=False),
        sa.Column('platform', sa.String(length=50), nullable=True),
        sa.Column('item_id', sa.String(length=100), nullable=True),
        sa.Column('shop_id', sa.String(length=100), nullable=True),
        sa.Column('total_reviews', sa.Integer(), nullable=True),
        sa.Column('avg_rating', sa.Float(), nullable=True),
        sa.Column('sentiment_counts', sa.JSON(), nullable=True),
        sa.Column('sentiment_percentages', sa.JSON(), nullable=True),
        sa.Column('rating_distribution', sa.JSON(), nullable=True),
        sa.Column('overall_score', sa.Float(), nullable=True),
        sa.Column('recommendation_verdict', sa.String(length=50), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('analysis_data', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_product_snapshots_product_url'), 'product_snapshots', ['product_url'], unique=False)
    op.create_index(op.f('ix_product_snapshots_platform'), 'product_snapshots', ['platform'], unique=False)
    op.create_index(op.f('ix_product_snapshots_item_id'), 'product_snapshots', ['item_id'], unique=False)
    op.create_index(op.f('ix_product_snapshots_shop_id'), 'product_snapshots', ['shop_id'], unique=False)
    op.create_index(op.f('ix_product_snapshots_created_at'), 'product_snapshots', ['created_at'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_product_snapshots_created_at'), table_name='product_snapshots')
    op.drop_index(op.f('ix_product_snapshots_shop_id'), table_name='product_snapshots')
    op.drop_index(op.f('ix_product_snapshots_item_id'), table_name='product_snapshots')
    op.drop_index(op.f('ix_product_snapshots_platform'), table_name='product_snapshots')
    op.drop_index(op.f('ix_product_snapshots_product_url'), table_name='product_snapshots')
    op.drop_table('product_snapshots')
"""

# To use this migration:
# 1. Install Alembic: pip install alembic
# 2. Initialize: alembic init alembic
# 3. Configure alembic.ini to point to your database
# 4. Generate migration: alembic revision --autogenerate -m "add_product_snapshots"
# 5. Review and apply: alembic upgrade head

