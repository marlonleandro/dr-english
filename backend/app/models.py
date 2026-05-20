from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, SmallInteger, String, Text, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import ARRAY, ENUM, JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

CefrEnum = ENUM("A1", "A2", "B1", "B2", "C1", "C2", name="cefr_level")
CorrectionStyleEnum = ENUM("immediate", "gentle", "end", "mixed", name="correction_style")
TutorStyleEnum = ENUM("calm", "energetic", "direct", "patient", "challenging", name="tutor_style")
SessionStatusEnum = ENUM("scheduled", "active", "completed", "cancelled", "failed", name="session_status")
ResourceTypeEnum = ENUM("image", "audio", "document", "flashcard", "scenario", name="resource_type")
AiModelKindEnum = ENUM("realtime", "transcription", "text", "tts", "image", name="ai_model_kind")


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    password: Mapped[str | None] = mapped_column(String(120))
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    native_language: Mapped[str] = mapped_column(Text, nullable=False, server_default="Espanol")
    country: Mapped[str | None] = mapped_column(Text)
    timezone: Mapped[str] = mapped_column(Text, nullable=False, server_default="America/Lima")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))

    learner_profile: Mapped["LearnerProfile | None"] = relationship(back_populates="user", cascade="all, delete-orphan")
    professional_profile: Mapped["ProfessionalProfile | None"] = relationship(back_populates="user", cascade="all, delete-orphan")
    interests: Mapped[list["LearnerInterest"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_users_email", "email"),)


class LearnerProfile(Base, TimestampMixin):
    __tablename__ = "learner_profiles"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    age: Mapped[int | None] = mapped_column(SmallInteger)
    current_level: Mapped[str] = mapped_column(CefrEnum, nullable=False, server_default="A2")
    target_level: Mapped[str] = mapped_column(CefrEnum, nullable=False, server_default="B2")
    weekly_minutes: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="90")
    correction_style: Mapped[str] = mapped_column(CorrectionStyleEnum, nullable=False, server_default="mixed")
    tutor_style: Mapped[str] = mapped_column(TutorStyleEnum, nullable=False, server_default="patient")
    confidence_notes: Mapped[str | None] = mapped_column(Text)
    learning_goals: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))
    avoided_topics: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))

    user: Mapped[User] = relationship(back_populates="learner_profile")

    __table_args__ = (CheckConstraint("age IS NULL OR age BETWEEN 13 AND 120", name="ck_learner_profiles_age"),)


class ProfessionalProfile(Base, TimestampMixin):
    __tablename__ = "professional_profiles"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    profession: Mapped[str] = mapped_column(Text, nullable=False)
    industry: Mapped[str | None] = mapped_column(Text)
    role_title: Mapped[str] = mapped_column(Text, nullable=False)
    work_situations: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))
    technical_vocabulary: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))
    recurring_tasks: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))

    user: Mapped[User] = relationship(back_populates="professional_profile")


class LearnerInterest(Base):
    __tablename__ = "learner_interests"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    preference_weight: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user: Mapped[User] = relationship(back_populates="interests")

    __table_args__ = (
        UniqueConstraint("user_id", "topic", name="uq_learner_interests_user_topic"),
        CheckConstraint("preference_weight BETWEEN 1 AND 5", name="ck_learner_interests_preference_weight"),
    )


class LearningPlan(Base, TimestampMixin):
    __tablename__ = "learning_plans"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    cefr_start: Mapped[str] = mapped_column(CefrEnum, nullable=False)
    cefr_target: Mapped[str] = mapped_column(CefrEnum, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("TRUE"))
    generated_by_model: Mapped[str | None] = mapped_column(Text)

    modules: Mapped[list["WeeklyModule"]] = relationship(back_populates="learning_plan", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_learning_plans_user_active", "user_id", "is_active"),)


class WeeklyModule(Base, TimestampMixin):
    __tablename__ = "weekly_modules"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    learning_plan_id: Mapped[UUID] = mapped_column(ForeignKey("learning_plans.id", ondelete="CASCADE"), nullable=False)
    week_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    speaking_goal: Mapped[str] = mapped_column(Text, nullable=False)
    listening_goal: Mapped[str] = mapped_column(Text, nullable=False)
    grammar_focus: Mapped[str] = mapped_column(Text, nullable=False)
    professional_scenario: Mapped[str] = mapped_column(Text, nullable=False)
    hobby_prompt: Mapped[str | None] = mapped_column(Text)

    learning_plan: Mapped[LearningPlan] = relationship(back_populates="modules")

    __table_args__ = (
        UniqueConstraint("learning_plan_id", "week_number", name="uq_weekly_modules_plan_week"),
        CheckConstraint("week_number > 0", name="ck_weekly_modules_week_number"),
        Index("idx_weekly_modules_plan_week", "learning_plan_id", "week_number"),
    )


class Lesson(Base, TimestampMixin):
    __tablename__ = "lessons"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    weekly_module_id: Mapped[UUID] = mapped_column(ForeignKey("weekly_modules.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="15")
    lesson_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")

    __table_args__ = (
        UniqueConstraint("weekly_module_id", "lesson_order", name="uq_lessons_module_order"),
        CheckConstraint("estimated_minutes > 0", name="ck_lessons_estimated_minutes"),
        CheckConstraint("lesson_order > 0", name="ck_lessons_lesson_order"),
        Index("idx_lessons_module_order", "weekly_module_id", "lesson_order"),
    )


class AiModel(Base):
    __tablename__ = "ai_models"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    model_name: Mapped[str] = mapped_column(Text, nullable=False)
    model_kind: Mapped[str] = mapped_column(AiModelKindEnum, nullable=False)
    provider: Mapped[str] = mapped_column(Text, nullable=False, server_default="microsoft_foundry")
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (UniqueConstraint("model_name", "model_kind", "purpose", name="uq_ai_models_model_kind_purpose"),)


class Session(Base, TimestampMixin):
    __tablename__ = "sessions"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    lesson_id: Mapped[UUID | None] = mapped_column(ForeignKey("lessons.id", ondelete="SET NULL"))
    status: Mapped[str] = mapped_column(SessionStatusEnum, nullable=False, server_default="scheduled")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    realtime_model_id: Mapped[UUID | None] = mapped_column(ForeignKey("ai_models.id", ondelete="SET NULL"))
    native_language_used_seconds: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    emotional_check_in: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    session_metadata: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    __table_args__ = (
        CheckConstraint("duration_seconds IS NULL OR duration_seconds >= 0", name="ck_sessions_duration_seconds"),
        CheckConstraint("native_language_used_seconds >= 0", name="ck_sessions_native_language_used_seconds"),
        Index("idx_sessions_user_created", "user_id", "created_at"),
        Index("idx_sessions_status", "status"),
    )


class Transcript(Base):
    __tablename__ = "transcripts"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    model_id: Mapped[UUID | None] = mapped_column(ForeignKey("ai_models.id", ondelete="SET NULL"))
    language: Mapped[str | None] = mapped_column(Text)
    transcript_text: Mapped[str] = mapped_column(Text, nullable=False)
    diarized_segments: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("word_count >= 0", name="ck_transcripts_word_count"),
        Index("idx_transcripts_session", "session_id"),
    )


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id: Mapped[UUID | None] = mapped_column(ForeignKey("sessions.id", ondelete="SET NULL"))
    model_id: Mapped[UUID | None] = mapped_column(ForeignKey("ai_models.id", ondelete="SET NULL"))
    cefr_level: Mapped[str] = mapped_column(CefrEnum, nullable=False)
    fluency_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    pronunciation_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    grammar_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    vocabulary_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    listening_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    interaction_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    confidence_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    evidence: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    next_actions: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("fluency_score BETWEEN 0 AND 100", name="ck_assessments_fluency_score"),
        CheckConstraint("pronunciation_score BETWEEN 0 AND 100", name="ck_assessments_pronunciation_score"),
        CheckConstraint("grammar_score BETWEEN 0 AND 100", name="ck_assessments_grammar_score"),
        CheckConstraint("vocabulary_score BETWEEN 0 AND 100", name="ck_assessments_vocabulary_score"),
        CheckConstraint("listening_score BETWEEN 0 AND 100", name="ck_assessments_listening_score"),
        CheckConstraint("interaction_score BETWEEN 0 AND 100", name="ck_assessments_interaction_score"),
        CheckConstraint("confidence_score BETWEEN 0 AND 100", name="ck_assessments_confidence_score"),
        Index("idx_assessments_user_created", "user_id", "created_at"),
        Index("idx_assessments_session", "session_id"),
    )


class FeedbackItem(Base):
    __tablename__ = "feedback_items"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    assessment_id: Mapped[UUID | None] = mapped_column(ForeignKey("assessments.id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(Text, nullable=False)
    original_text: Mapped[str | None] = mapped_column(Text)
    improved_text: Mapped[str | None] = mapped_column(Text)
    explanation_native_language: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("severity BETWEEN 1 AND 5", name="ck_feedback_items_severity"),
        Index("idx_feedback_session", "session_id"),
    )


class GeneratedResource(Base):
    __tablename__ = "generated_resources"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id: Mapped[UUID | None] = mapped_column(ForeignKey("sessions.id", ondelete="SET NULL"))
    model_id: Mapped[UUID | None] = mapped_column(ForeignKey("ai_models.id", ondelete="SET NULL"))
    resource_type: Mapped[str] = mapped_column(ResourceTypeEnum, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    prompt: Mapped[str | None] = mapped_column(Text)
    storage_url: Mapped[str | None] = mapped_column(Text)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (Index("idx_resources_user_created", "user_id", "created_at"),)


class AudioAsset(Base):
    __tablename__ = "audio_assets"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"))
    session_id: Mapped[UUID | None] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    storage_url: Mapped[str] = mapped_column(Text, nullable=False)
    mime_type: Mapped[str] = mapped_column(Text, nullable=False, server_default="audio/mpeg")
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    consent_granted: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("FALSE"))
    retention_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        CheckConstraint("duration_seconds IS NULL OR duration_seconds >= 0", name="ck_audio_assets_duration_seconds"),
        Index("idx_audio_assets_user_created", "user_id", "created_at"),
    )
