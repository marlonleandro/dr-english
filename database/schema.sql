-- Dr. English PostgreSQL 16 schema
-- Database: drenglish_db
-- Owner/user: drenglish_user
-- Execute with: psql -U drenglish_user -d drenglish_db -f database/schema.sql

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TYPE cefr_level AS ENUM ('A1', 'A2', 'B1', 'B2', 'C1', 'C2');
CREATE TYPE correction_style AS ENUM ('immediate', 'gentle', 'end', 'mixed');
CREATE TYPE tutor_style AS ENUM ('calm', 'energetic', 'direct', 'patient', 'challenging');
CREATE TYPE session_status AS ENUM ('scheduled', 'active', 'completed', 'cancelled', 'failed');
CREATE TYPE resource_type AS ENUM ('image', 'audio', 'document', 'flashcard', 'scenario');
CREATE TYPE ai_model_kind AS ENUM ('realtime', 'transcription', 'text', 'tts', 'image');

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(120),
    display_name VARCHAR(120) NOT NULL,
    native_language VARCHAR(120) NOT NULL DEFAULT 'Español',
    country VARCHAR(120) ,
    timezone VARCHAR(120)  NOT NULL DEFAULT 'America/Lima',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE learner_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    age SMALLINT CHECK (age IS NULL OR age BETWEEN 13 AND 120),
    current_level cefr_level NOT NULL DEFAULT 'A2',
    target_level cefr_level NOT NULL DEFAULT 'B2',
    weekly_minutes SMALLINT NOT NULL DEFAULT 90 CHECK (weekly_minutes > 0),
    correction_style correction_style NOT NULL DEFAULT 'mixed',
    tutor_style tutor_style NOT NULL DEFAULT 'patient',
    confidence_notes TEXT,
    learning_goals TEXT[] NOT NULL DEFAULT '{}',
    avoided_topics TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE professional_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    profession TEXT NOT NULL,
    industry TEXT,
    role_title TEXT NOT NULL,
    work_situations TEXT[] NOT NULL DEFAULT '{}',
    technical_vocabulary TEXT[] NOT NULL DEFAULT '{}',
    recurring_tasks TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE learner_interests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic TEXT NOT NULL,
    preference_weight SMALLINT NOT NULL DEFAULT 1 CHECK (preference_weight BETWEEN 1 AND 5),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, topic)
);

CREATE TABLE learning_plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    cefr_start cefr_level NOT NULL,
    cefr_target cefr_level NOT NULL,
    summary TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    generated_by_model TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE weekly_modules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learning_plan_id UUID NOT NULL REFERENCES learning_plans(id) ON DELETE CASCADE,
    week_number INTEGER NOT NULL CHECK (week_number > 0),
    title TEXT NOT NULL,
    speaking_goal TEXT NOT NULL,
    listening_goal TEXT NOT NULL,
    grammar_focus TEXT NOT NULL,
    professional_scenario TEXT NOT NULL,
    hobby_prompt TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (learning_plan_id, week_number)
);

CREATE TABLE lessons (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    weekly_module_id UUID NOT NULL REFERENCES weekly_modules(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    objective TEXT NOT NULL,
    estimated_minutes SMALLINT NOT NULL DEFAULT 15 CHECK (estimated_minutes > 0),
    lesson_order SMALLINT NOT NULL DEFAULT 1 CHECK (lesson_order > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (weekly_module_id, lesson_order)
);

CREATE TABLE ai_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_name TEXT NOT NULL,
    model_kind ai_model_kind NOT NULL,
    provider TEXT NOT NULL DEFAULT 'microsoft_foundry',
    purpose TEXT NOT NULL,
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (model_name, model_kind, purpose)
);

CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
    status session_status NOT NULL DEFAULT 'scheduled',
    started_at TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,
    duration_seconds INTEGER CHECK (duration_seconds IS NULL OR duration_seconds >= 0),
    realtime_model_id UUID REFERENCES ai_models(id) ON DELETE SET NULL,
    native_language_used_seconds INTEGER NOT NULL DEFAULT 0 CHECK (native_language_used_seconds >= 0),
    emotional_check_in JSONB NOT NULL DEFAULT '{}'::jsonb,
    session_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE transcripts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    model_id UUID REFERENCES ai_models(id) ON DELETE SET NULL,
    language TEXT,
    transcript_text TEXT NOT NULL,
    diarized_segments JSONB NOT NULL DEFAULT '[]'::jsonb,
    word_count INTEGER NOT NULL DEFAULT 0 CHECK (word_count >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID REFERENCES sessions(id) ON DELETE SET NULL,
    model_id UUID REFERENCES ai_models(id) ON DELETE SET NULL,
    cefr_level cefr_level NOT NULL,
    fluency_score SMALLINT NOT NULL CHECK (fluency_score BETWEEN 0 AND 100),
    pronunciation_score SMALLINT NOT NULL CHECK (pronunciation_score BETWEEN 0 AND 100),
    grammar_score SMALLINT NOT NULL CHECK (grammar_score BETWEEN 0 AND 100),
    vocabulary_score SMALLINT NOT NULL CHECK (vocabulary_score BETWEEN 0 AND 100),
    listening_score SMALLINT NOT NULL CHECK (listening_score BETWEEN 0 AND 100),
    interaction_score SMALLINT NOT NULL CHECK (interaction_score BETWEEN 0 AND 100),
    confidence_score SMALLINT NOT NULL CHECK (confidence_score BETWEEN 0 AND 100),
    evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    next_actions TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE feedback_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    assessment_id UUID REFERENCES assessments(id) ON DELETE SET NULL,
    title TEXT NOT NULL,
    original_text TEXT,
    improved_text TEXT,
    explanation_native_language TEXT NOT NULL,
    category TEXT NOT NULL,
    severity SMALLINT NOT NULL DEFAULT 1 CHECK (severity BETWEEN 1 AND 5),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE generated_resources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID REFERENCES sessions(id) ON DELETE SET NULL,
    model_id UUID REFERENCES ai_models(id) ON DELETE SET NULL,
    resource_type resource_type NOT NULL,
    title TEXT NOT NULL,
    prompt TEXT,
    storage_url TEXT,
    content JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE audio_assets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    storage_url TEXT NOT NULL,
    mime_type TEXT NOT NULL DEFAULT 'audio/mpeg',
    duration_seconds INTEGER CHECK (duration_seconds IS NULL OR duration_seconds >= 0),
    consent_granted BOOLEAN NOT NULL DEFAULT FALSE,
    retention_until TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_learning_plans_user_active ON learning_plans(user_id, is_active);
CREATE INDEX idx_weekly_modules_plan_week ON weekly_modules(learning_plan_id, week_number);
CREATE INDEX idx_lessons_module_order ON lessons(weekly_module_id, lesson_order);
CREATE INDEX idx_sessions_user_created ON sessions(user_id, created_at DESC);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_transcripts_session ON transcripts(session_id);
CREATE INDEX idx_assessments_user_created ON assessments(user_id, created_at DESC);
CREATE INDEX idx_assessments_session ON assessments(session_id);
CREATE INDEX idx_feedback_session ON feedback_items(session_id);
CREATE INDEX idx_resources_user_created ON generated_resources(user_id, created_at DESC);
CREATE INDEX idx_audio_assets_user_created ON audio_assets(user_id, created_at DESC);

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_learner_profiles_updated_at
BEFORE UPDATE ON learner_profiles
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_professional_profiles_updated_at
BEFORE UPDATE ON professional_profiles
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_learning_plans_updated_at
BEFORE UPDATE ON learning_plans
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_weekly_modules_updated_at
BEFORE UPDATE ON weekly_modules
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_lessons_updated_at
BEFORE UPDATE ON lessons
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_sessions_updated_at
BEFORE UPDATE ON sessions
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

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
