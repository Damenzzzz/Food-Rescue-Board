"""init tables

Revision ID: 0001
Revises: 
Create Date: 2026-12-15 15:49:26.930523
"""
from alembic import op
import sqlalchemy as sa


revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('full_name', sa.String(length=100), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('role', sa.String(length=20), server_default='customer', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("role IN ('owner', 'baker', 'cashier', 'customer')", name='ck_users_role'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email')
    )
    op.create_table('offers',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('baker_id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('description', sa.Text(), server_default='', nullable=False),
    sa.Column('image', sa.String(length=100), nullable=False),
    sa.Column('original_price', sa.Integer(), nullable=False),
    sa.Column('discount_price', sa.Integer(), nullable=False),
    sa.Column('total_portions', sa.Integer(), nullable=False),
    sa.Column('available_portions', sa.Integer(), nullable=False),
    sa.Column('pickup_deadline', sa.DateTime(timezone=True), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('available_portions >= 0 AND available_portions <= total_portions', name='ck_offers_available_portions'),
    sa.CheckConstraint('discount_price > 0 AND discount_price < original_price', name='ck_offers_discount_price'),
    sa.CheckConstraint('original_price > 0', name='ck_offers_original_price'),
    sa.CheckConstraint('total_portions > 0', name='ck_offers_total_portions'),
    sa.ForeignKeyConstraint(['baker_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('reservations',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('offer_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('quantity', sa.Integer(), nullable=False),
    sa.Column('unit_price', sa.Integer(), nullable=False),
    sa.Column('pickup_code', sa.String(length=6), nullable=False),
    sa.Column('status', sa.String(length=20), server_default='active', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('collected_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint("status IN ('active', 'cancelled', 'collected')", name='ck_reservations_status'),
    sa.CheckConstraint('quantity > 0', name='ck_reservations_quantity'),
    sa.ForeignKeyConstraint(['offer_id'], ['offers.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('pickup_code')
    )
    op.create_index('uq_reservations_one_active', 'reservations', ['offer_id', 'user_id'], unique=True, postgresql_where=sa.text("status = 'active'"))


def downgrade():
    op.drop_index('uq_reservations_one_active', table_name='reservations', postgresql_where=sa.text("status = 'active'"))
    op.drop_table('reservations')
    op.drop_table('offers')
    op.drop_table('users')