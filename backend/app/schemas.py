from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class CefrLevel(str, Enum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class CorrectionStyle(str, Enum):
    immediate = "immediate"
    gentle = "gentle"
    end = "end"
    mixed = "mixed"


class TutorStyle(str, Enum):
    calm = "calm"
    energetic = "energetic"
    direct = "direct"
    patient = "patient"
    challenging = "challenging"


class SessionStatus(str, Enum):
    scheduled = "scheduled"
    active = "active"
    completed = "completed"
    cancelled = "cancelled"
    failed = "failed"


class ResourceType(str, Enum):
    image = "image"
    audio = "audio"
    document = "document"
    flashcard = "flashcard"
    scenario = "scenario"


class LearnerProfile(BaseModel):
    name: str = ""
    age: str = ""
    nativeLanguage: str = "Espanol"
    country: str = "Peru"
    currentLevel: CefrLevel = CefrLevel.A2
    targetLevel: CefrLevel = CefrLevel.B2
    weeklyMinutes: str = "90"
    correctionStyle: str = "mixed"
    profession: str = ""
    industry: str = ""
    role: str = ""
    workSituations: list[str] = Field(default_factory=list)
    technicalVocabulary: str = ""
    hobbies: list[str] = Field(default_factory=list)
    preferredTopics: str = ""
    avoidedTopics: str = ""
    tutorStyle: str = "patient"


class WeeklyModule(BaseModel):
    week: int
    title: str
    speakingGoal: str
    listeningGoal: str
    grammarFocus: str
    professionalScenario: str
    hobbyPrompt: str


class LearningPlan(BaseModel):
    cefrEstimate: CefrLevel
    confidence: int
    summary: str
    modules: list[WeeklyModule]


class FeedbackItem(BaseModel):
    title: str
    original: str
    improved: str
    explanation: str


class SessionReport(BaseModel):
    minutes: int
    fluencyScore: int
    listeningScore: int
    confidenceScore: int
    nextPractice: str
    feedback: list[FeedbackItem]


class SessionReportRequest(BaseModel):
    profile: LearnerProfile


class RealtimeSessionRequest(BaseModel):
    profile: LearnerProfile


class RealtimeSessionResponse(BaseModel):
    model: str
    voice: str
    instructions: str
    status: str
    client_secret: str | None = None
    message: str | None = None


class LearnerProfileCreate(BaseModel):
    age: int | None = Field(default=None, ge=13, le=120)
    currentLevel: CefrLevel = CefrLevel.A2
    targetLevel: CefrLevel = CefrLevel.B2
    weeklyMinutes: int = Field(default=90, gt=0)
    correctionStyle: CorrectionStyle = CorrectionStyle.mixed
    tutorStyle: TutorStyle = TutorStyle.patient
    confidenceNotes: str | None = None
    learningGoals: list[str] = Field(default_factory=list)
    avoidedTopics: list[str] = Field(default_factory=list)


class ProfessionalProfileCreate(BaseModel):
    profession: str = Field(min_length=1, max_length=200)
    industry: str | None = None
    roleTitle: str = Field(min_length=1, max_length=200)
    workSituations: list[str] = Field(default_factory=list)
    technicalVocabulary: list[str] = Field(default_factory=list)
    recurringTasks: list[str] = Field(default_factory=list)


class UserCreate(BaseModel):
    email: EmailStr | None = None
    password: str = Field(min_length=8, max_length=72)
    displayName: str = Field(min_length=1, max_length=160)
    nativeLanguage: str = "Espanol"
    country: str | None = "Peru"
    timezone: str = "America/Lima"
    learner: LearnerProfileCreate
    professional: ProfessionalProfileCreate
    interests: list[str] = Field(default_factory=list)


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    displayName: str | None = Field(default=None, min_length=1, max_length=160)
    nativeLanguage: str | None = None
    country: str | None = None
    timezone: str | None = None
    isActive: bool | None = None


class UserResponse(BaseModel):
    id: UUID
    email: str | None
    displayName: str
    nativeLanguage: str
    country: str | None
    timezone: str
    isActive: bool
    createdAt: datetime
    updatedAt: datetime


class LearnerProfileResponse(LearnerProfileCreate):
    id: UUID
    userId: UUID
    createdAt: datetime
    updatedAt: datetime


class ProfessionalProfileResponse(ProfessionalProfileCreate):
    id: UUID
    userId: UUID
    createdAt: datetime
    updatedAt: datetime


class UserProfileResponse(BaseModel):
    user: UserResponse
    learner: LearnerProfileResponse | None
    professional: ProfessionalProfileResponse | None
    interests: list[str]


class WeeklyModuleCreate(BaseModel):
    weekNumber: int = Field(gt=0)
    title: str
    speakingGoal: str
    listeningGoal: str
    grammarFocus: str
    professionalScenario: str
    hobbyPrompt: str | None = None


class LearningPlanCreate(BaseModel):
    userId: UUID
    title: str = "Plan personalizado Dr. English"
    cefrStart: CefrLevel
    cefrTarget: CefrLevel
    summary: str
    generatedByModel: str | None = "azure-openai-deployment"
    modules: list[WeeklyModuleCreate] = Field(default_factory=list)


class WeeklyModuleResponse(WeeklyModuleCreate):
    id: UUID
    learningPlanId: UUID
    createdAt: datetime
    updatedAt: datetime


class LearningPlanResponse(BaseModel):
    id: UUID
    userId: UUID
    title: str
    cefrStart: CefrLevel
    cefrTarget: CefrLevel
    summary: str
    isActive: bool
    generatedByModel: str | None
    createdAt: datetime
    updatedAt: datetime
    modules: list[WeeklyModuleResponse] = Field(default_factory=list)


class SessionCreate(BaseModel):
    userId: UUID
    lessonId: UUID | None = None
    status: SessionStatus = SessionStatus.active
    emotionalCheckIn: dict[str, Any] = Field(default_factory=dict)
    sessionMetadata: dict[str, Any] = Field(default_factory=dict)


class SessionComplete(BaseModel):
    durationSeconds: int = Field(ge=0)
    nativeLanguageUsedSeconds: int = Field(default=0, ge=0)
    sessionMetadata: dict[str, Any] = Field(default_factory=dict)


class SessionResponse(BaseModel):
    id: UUID
    userId: UUID
    lessonId: UUID | None
    status: SessionStatus
    startedAt: datetime | None
    endedAt: datetime | None
    durationSeconds: int | None
    nativeLanguageUsedSeconds: int
    emotionalCheckIn: dict[str, Any]
    sessionMetadata: dict[str, Any]
    createdAt: datetime
    updatedAt: datetime


class TranscriptCreate(BaseModel):
    transcriptText: str = Field(min_length=1)
    language: str | None = None
    diarizedSegments: list[dict[str, Any]] = Field(default_factory=list)
    modelName: str | None = "azure-openai-transcription-deployment"


class TranscriptResponse(BaseModel):
    id: UUID
    sessionId: UUID
    language: str | None
    transcriptText: str
    diarizedSegments: list[dict[str, Any]]
    wordCount: int
    createdAt: datetime


class AssessmentCreate(BaseModel):
    cefrLevel: CefrLevel
    fluencyScore: int = Field(ge=0, le=100)
    pronunciationScore: int = Field(ge=0, le=100)
    grammarScore: int = Field(ge=0, le=100)
    vocabularyScore: int = Field(ge=0, le=100)
    listeningScore: int = Field(ge=0, le=100)
    interactionScore: int = Field(ge=0, le=100)
    confidenceScore: int = Field(ge=0, le=100)
    evidence: dict[str, Any] = Field(default_factory=dict)
    nextActions: list[str] = Field(default_factory=list)
    modelName: str | None = "azure-openai-deployment"


class AssessmentResponse(AssessmentCreate):
    id: UUID
    userId: UUID
    sessionId: UUID | None
    createdAt: datetime


class FeedbackItemCreate(BaseModel):
    title: str
    originalText: str | None = None
    improvedText: str | None = None
    explanationNativeLanguage: str
    category: str = "speaking"
    severity: int = Field(default=1, ge=1, le=5)
    assessmentId: UUID | None = None


class FeedbackItemResponse(FeedbackItemCreate):
    id: UUID
    sessionId: UUID
    createdAt: datetime


class GeneratedResourceCreate(BaseModel):
    userId: UUID
    sessionId: UUID | None = None
    resourceType: ResourceType
    title: str
    prompt: str | None = None
    storageUrl: str | None = None
    content: dict[str, Any] = Field(default_factory=dict)
    modelName: str | None = "azure-openai-image-deployment"


class GeneratedResourceResponse(GeneratedResourceCreate):
    id: UUID
    createdAt: datetime


class DashboardResponse(BaseModel):
    profile: UserProfileResponse
    activePlan: LearningPlanResponse | None
    latestAssessment: AssessmentResponse | None
    recentSessions: list[SessionResponse]


class LegacyLearningPlanRequest(LearnerProfile):
    @field_validator("weeklyMinutes", mode="before")
    @classmethod
    def normalize_weekly_minutes(cls, value: object) -> str:
        return str(value)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=120)


class RefreshTokenRequest(BaseModel):
    refreshToken: str


class TokenResponse(BaseModel):
    accessToken: str
    refreshToken: str
    tokenType: str = "bearer"
    expiresIn: int


class CurrentUser(BaseModel):
    id: UUID
    email: str | None = None


class InterestsUpdate(BaseModel):
    interests: list[str] = Field(default_factory=list)


class ChangePasswordRequest(BaseModel):
    currentPassword: str = Field(min_length=1, max_length=120)
    newPassword: str = Field(min_length=8, max_length=72)


class DiagnoseRequest(BaseModel):
    transcriptText: str | None = None


class DiagnoseResponse(BaseModel):
    assessment: AssessmentResponse
    plan: LearningPlanResponse
    isStub: bool = False


class TranscribeResponse(BaseModel):
    text: str
    isStub: bool
