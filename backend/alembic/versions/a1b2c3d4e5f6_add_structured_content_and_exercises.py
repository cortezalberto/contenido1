"""Add structured content and exercise banks

Revision ID: a1b2c3d4e5f6
Revises: f0d5de5e011a
Create Date: 2025-11-28 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = 'f0d5de5e011a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to contents table for structured content
    op.add_column('contents', sa.Column('structured_content', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('learning_objectives', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('sections', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('examples', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('mini_activities', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('reflection_questions', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('contents', sa.Column('summary', sa.Text(), nullable=True))
    op.add_column('contents', sa.Column('num_sections', sa.Integer(), nullable=True))
    op.add_column('contents', sa.Column('num_examples', sa.Integer(), nullable=True))
    op.add_column('contents', sa.Column('num_objectives', sa.Integer(), nullable=True))
    op.add_column('contents', sa.Column('generation_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True))

    # Add new columns to question_banks for difficulty counts
    op.add_column('question_banks', sa.Column('basic_count', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('question_banks', sa.Column('intermediate_count', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('question_banks', sa.Column('advanced_count', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('question_banks', sa.Column('generation_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True))

    # Create exercise_banks table
    op.create_table('exercise_banks',
        sa.Column('unit_id', sa.UUID(as_uuid=False), nullable=False),
        sa.Column('exercises', postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default='[]'),
        sa.Column('programming_language', sa.String(length=30), nullable=True, server_default='python'),
        sa.Column('basic_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('intermediate_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('advanced_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('total_exercises', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('pdf_url', sa.String(length=500), nullable=True),
        sa.Column('drive_file_id', sa.String(length=100), nullable=True),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('llm_provider', sa.String(length=50), nullable=True),
        sa.Column('llm_model', sa.String(length=50), nullable=True),
        sa.Column('generation_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('id', sa.UUID(as_uuid=False), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('unit_id')
    )
    op.create_index('idx_exercise_banks_unit', 'exercise_banks', ['unit_id'], unique=False)


def downgrade() -> None:
    # Drop exercise_banks table
    op.drop_index('idx_exercise_banks_unit', table_name='exercise_banks')
    op.drop_table('exercise_banks')

    # Remove new columns from question_banks
    op.drop_column('question_banks', 'generation_config')
    op.drop_column('question_banks', 'advanced_count')
    op.drop_column('question_banks', 'intermediate_count')
    op.drop_column('question_banks', 'basic_count')

    # Remove new columns from contents
    op.drop_column('contents', 'generation_config')
    op.drop_column('contents', 'num_objectives')
    op.drop_column('contents', 'num_examples')
    op.drop_column('contents', 'num_sections')
    op.drop_column('contents', 'summary')
    op.drop_column('contents', 'reflection_questions')
    op.drop_column('contents', 'mini_activities')
    op.drop_column('contents', 'examples')
    op.drop_column('contents', 'sections')
    op.drop_column('contents', 'learning_objectives')
    op.drop_column('contents', 'structured_content')
