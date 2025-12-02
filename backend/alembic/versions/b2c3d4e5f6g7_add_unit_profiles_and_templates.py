"""Add unit profiles, prompt templates, video scripts and generation history

Revision ID: b2c3d4e5f6g7
Revises: a1b2c3d4e5f6
Create Date: 2025-11-29 20:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6g7'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create prompt_templates table
    op.create_table('prompt_templates',
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('subject_id', sa.UUID(as_uuid=False), nullable=True),
        sa.Column('career_id', sa.UUID(as_uuid=False), nullable=True),
        sa.Column('is_global', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('explanation_style', sa.String(length=20), nullable=False, server_default='intermediate'),
        sa.Column('pedagogical_approach', sa.String(length=30), nullable=False, server_default='step_by_step'),
        sa.Column('content_type', sa.String(length=20), nullable=False, server_default='mixed'),
        sa.Column('theory_prompt_base', sa.Text(), nullable=True),
        sa.Column('exercises_prompt_base', sa.Text(), nullable=True),
        sa.Column('mcq_prompt_base', sa.Text(), nullable=True),
        sa.Column('video_script_prompt_base', sa.Text(), nullable=True),
        sa.Column('special_instructions', sa.Text(), nullable=True),
        sa.Column('created_by', sa.UUID(as_uuid=False), nullable=True),
        sa.Column('id', sa.UUID(as_uuid=False), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['career_id'], ['careers.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['subject_id'], ['subjects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_prompt_templates_career', 'prompt_templates', ['career_id'], unique=False)
    op.create_index('idx_prompt_templates_global', 'prompt_templates', ['is_global'], unique=False)
    op.create_index('idx_prompt_templates_subject', 'prompt_templates', ['subject_id'], unique=False)

    # Create unit_profiles table
    op.create_table('unit_profiles',
        sa.Column('unit_id', sa.UUID(as_uuid=False), nullable=False),
        # Pedagogical configuration
        sa.Column('explanation_style', sa.String(length=20), nullable=False, server_default='intermediate'),
        sa.Column('pedagogical_approach', sa.String(length=30), nullable=False, server_default='step_by_step'),
        sa.Column('programming_language', sa.String(length=20), nullable=True),
        sa.Column('content_type', sa.String(length=20), nullable=False, server_default='mixed'),
        # Theory configuration
        sa.Column('theory_depth', sa.String(length=20), nullable=False, server_default='intermediate'),
        sa.Column('theory_extension', sa.Integer(), nullable=False, server_default='10'),
        sa.Column('theory_style', sa.String(length=30), nullable=False, server_default='didactic'),
        # Exercises configuration
        sa.Column('exercise_count', sa.Integer(), nullable=False, server_default='20'),
        sa.Column('exercise_types', sa.String(length=20), nullable=False, server_default='mixed'),
        sa.Column('exercise_difficulty', sa.Integer(), nullable=False, server_default='2'),
        sa.Column('include_solutions', sa.String(length=20), nullable=False, server_default='hints'),
        # MCQ configuration
        sa.Column('mcq_count', sa.Integer(), nullable=False, server_default='15'),
        sa.Column('mcq_destination', sa.String(length=20), nullable=False, server_default='moodle'),
        sa.Column('mcq_include_justification', sa.Boolean(), nullable=False, server_default='true'),
        # Video script configuration
        sa.Column('video_duration', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('video_tone', sa.String(length=20), nullable=False, server_default='approachable'),
        sa.Column('video_focus', sa.String(length=30), nullable=False, server_default='conceptual'),
        # Custom prompt (advanced mode)
        sa.Column('custom_prompt_base', sa.Text(), nullable=True),
        sa.Column('custom_instructions', sa.Text(), nullable=True),
        sa.Column('template_id', sa.UUID(as_uuid=False), nullable=True),
        # Base columns
        sa.Column('id', sa.UUID(as_uuid=False), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['template_id'], ['prompt_templates.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('unit_id')
    )
    op.create_index('idx_unit_profiles_unit', 'unit_profiles', ['unit_id'], unique=False)

    # Create video_scripts table
    op.create_table('video_scripts',
        sa.Column('unit_id', sa.UUID(as_uuid=False), nullable=False),
        sa.Column('script_content', sa.Text(), nullable=False),
        sa.Column('duration_minutes', sa.Integer(), nullable=False),
        sa.Column('tone', sa.String(length=20), nullable=False),
        sa.Column('focus', sa.String(length=30), nullable=False),
        sa.Column('word_count', sa.Integer(), nullable=True),
        sa.Column('estimated_duration_seconds', sa.Integer(), nullable=True),
        sa.Column('llm_provider', sa.String(length=50), nullable=True),
        sa.Column('llm_model', sa.String(length=50), nullable=True),
        sa.Column('id', sa.UUID(as_uuid=False), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('unit_id')
    )
    op.create_index('idx_video_scripts_unit', 'video_scripts', ['unit_id'], unique=False)

    # Create generation_history table
    op.create_table('generation_history',
        sa.Column('unit_id', sa.UUID(as_uuid=False), nullable=False),
        sa.Column('artifact_type', sa.String(length=20), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('content_snapshot', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('llm_provider', sa.String(length=20), nullable=False),
        sa.Column('llm_model', sa.String(length=50), nullable=False),
        sa.Column('parameters_used', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('prompt_used', sa.Text(), nullable=True),
        sa.Column('is_official', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('generated_by', sa.UUID(as_uuid=False), nullable=True),
        sa.Column('generated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('id', sa.UUID(as_uuid=False), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.ForeignKeyConstraint(['generated_by'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_generation_history_official', 'generation_history', ['unit_id', 'artifact_type', 'is_official'], unique=False)
    op.create_index('idx_generation_history_unit_artifact', 'generation_history', ['unit_id', 'artifact_type'], unique=False)


def downgrade() -> None:
    # Drop generation_history table
    op.drop_index('idx_generation_history_unit_artifact', table_name='generation_history')
    op.drop_index('idx_generation_history_official', table_name='generation_history')
    op.drop_table('generation_history')

    # Drop video_scripts table
    op.drop_index('idx_video_scripts_unit', table_name='video_scripts')
    op.drop_table('video_scripts')

    # Drop unit_profiles table
    op.drop_index('idx_unit_profiles_unit', table_name='unit_profiles')
    op.drop_table('unit_profiles')

    # Drop prompt_templates table
    op.drop_index('idx_prompt_templates_subject', table_name='prompt_templates')
    op.drop_index('idx_prompt_templates_global', table_name='prompt_templates')
    op.drop_index('idx_prompt_templates_career', table_name='prompt_templates')
    op.drop_table('prompt_templates')