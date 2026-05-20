"""Use Azure OpenAI deployments from Microsoft Foundry.

Revision ID: 202605170002
Revises: 202605170001
Create Date: 2026-05-17 03:45:00
"""

from alembic import op

revision = "202605170002"
down_revision = "202605170001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE ai_models SET provider = 'microsoft_foundry'")
    op.execute(
        """
        INSERT INTO ai_models (model_name, model_kind, provider, purpose, is_default)
        VALUES
            ('dr-english-realtime', 'realtime', 'microsoft_foundry', 'live_tutor_session', TRUE),
            ('dr-english-realtime-mini', 'realtime', 'microsoft_foundry', 'low_cost_live_tutor_session', FALSE),
            ('dr-english-transcription', 'transcription', 'microsoft_foundry', 'session_transcription', TRUE),
            ('dr-english-transcription-mini', 'transcription', 'microsoft_foundry', 'low_cost_session_transcription', FALSE),
            ('dr-english-main', 'text', 'microsoft_foundry', 'curriculum_assessment_feedback', TRUE),
            ('dr-english-tts', 'tts', 'microsoft_foundry', 'listening_practice_audio', TRUE),
            ('dr-english-image', 'image', 'microsoft_foundry', 'visual_learning_resources', TRUE)
        ON CONFLICT (model_name, model_kind, purpose) DO UPDATE
        SET provider = EXCLUDED.provider,
            is_default = EXCLUDED.is_default;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM ai_models
        WHERE model_name IN (
            'dr-english-realtime',
            'dr-english-realtime-mini',
            'dr-english-transcription',
            'dr-english-transcription-mini',
            'dr-english-main',
            'dr-english-tts',
            'dr-english-image'
        );
        """
    )
