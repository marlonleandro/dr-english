"""Initial Dr. English schema.

Revision ID: 202605170001
Revises:
Create Date: 2026-05-17 03:17:00
"""

from alembic import op

from app.database import Base
from app import models  # noqa: F401

revision = "202605170001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=True)
    _create_updated_at_function()
    _create_updated_at_triggers()
    _seed_ai_models()


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind, checkfirst=True)
    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")


def _create_updated_at_function() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION set_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = now();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )


def _create_trigger_if_missing(table_name: str, trigger_name: str) -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_trigger WHERE tgname = '{trigger_name}'
            ) THEN
                CREATE TRIGGER {trigger_name}
                BEFORE UPDATE ON {table_name}
                FOR EACH ROW EXECUTE FUNCTION set_updated_at();
            END IF;
        END $$;
        """
    )


def _create_updated_at_triggers() -> None:
    _create_trigger_if_missing("users", "trg_users_updated_at")
    _create_trigger_if_missing("learner_profiles", "trg_learner_profiles_updated_at")
    _create_trigger_if_missing("professional_profiles", "trg_professional_profiles_updated_at")
    _create_trigger_if_missing("learning_plans", "trg_learning_plans_updated_at")
    _create_trigger_if_missing("weekly_modules", "trg_weekly_modules_updated_at")
    _create_trigger_if_missing("lessons", "trg_lessons_updated_at")
    _create_trigger_if_missing("sessions", "trg_sessions_updated_at")


def _seed_ai_models() -> None:
    op.execute(
        """
        INSERT INTO ai_models (model_name, model_kind, purpose, is_default)
        VALUES
            ('dr-english-realtime', 'realtime', 'live_tutor_session', TRUE),
            ('dr-english-realtime-mini', 'realtime', 'low_cost_live_tutor_session', FALSE),
            ('dr-english-transcription', 'transcription', 'session_transcription', TRUE),
            ('dr-english-transcription-mini', 'transcription', 'low_cost_session_transcription', FALSE),
            ('dr-english-main', 'text', 'curriculum_assessment_feedback', TRUE),
            ('dr-english-tts', 'tts', 'listening_practice_audio', TRUE),
            ('dr-english-image', 'image', 'visual_learning_resources', TRUE)
        ON CONFLICT (model_name, model_kind, purpose) DO NOTHING;
        """
    )
