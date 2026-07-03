"""initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'nodes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_nodes_id'), 'nodes', ['id'], unique=False)
    op.create_index(op.f('ix_nodes_name'), 'nodes', ['name'], unique=True)
    
    op.create_table(
        'edges',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('destination_id', sa.Integer(), nullable=False),
        sa.Column('latency', sa.Float(), nullable=False),
        sa.CheckConstraint('latency > 0', name='check_latency_positive'),
        sa.ForeignKeyConstraint(['destination_id'], ['nodes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['nodes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('source_id', 'destination_id', name='unique_edge')
    )
    op.create_index(op.f('ix_edges_destination_id'), 'edges', ['destination_id'], unique=False)
    op.create_index(op.f('ix_edges_id'), 'edges', ['id'], unique=False)
    op.create_index(op.f('ix_edges_source_id'), 'edges', ['source_id'], unique=False)
    op.create_index('idx_edge_source_dest', 'edges', ['source_id', 'destination_id'], unique=False)
    
    op.create_table(
        'route_histories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=True),
        sa.Column('destination_id', sa.Integer(), nullable=True),
        sa.Column('total_latency', sa.Float(), nullable=False),
        sa.Column('path', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['destination_id'], ['nodes.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['source_id'], ['nodes.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_route_histories_created_at'), 'route_histories', ['created_at'], unique=False)
    op.create_index(op.f('ix_route_histories_destination_id'), 'route_histories', ['destination_id'], unique=False)
    op.create_index(op.f('ix_route_histories_id'), 'route_histories', ['id'], unique=False)
    op.create_index(op.f('ix_route_histories_source_id'), 'route_histories', ['source_id'], unique=False)
    op.create_index('idx_route_created_at', 'route_histories', ['created_at'], unique=False)
    op.create_index('idx_route_source_dest', 'route_histories', ['source_id', 'destination_id'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_route_source_dest', table_name='route_histories')
    op.drop_index('idx_route_created_at', table_name='route_histories')
    op.drop_index(op.f('ix_route_histories_source_id'), table_name='route_histories')
    op.drop_index(op.f('ix_route_histories_id'), table_name='route_histories')
    op.drop_index(op.f('ix_route_histories_destination_id'), table_name='route_histories')
    op.drop_index(op.f('ix_route_histories_created_at'), table_name='route_histories')
    op.drop_table('route_histories')
    
    op.drop_index('idx_edge_source_dest', table_name='edges')
    op.drop_index(op.f('ix_edges_source_id'), table_name='edges')
    op.drop_index(op.f('ix_edges_id'), table_name='edges')
    op.drop_index(op.f('ix_edges_destination_id'), table_name='edges')
    op.drop_table('edges')
    
    op.drop_index(op.f('ix_nodes_name'), table_name='nodes')
    op.drop_index(op.f('ix_nodes_id'), table_name='nodes')
    op.drop_table('nodes')
