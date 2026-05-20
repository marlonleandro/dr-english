import os
from datetime import UTC, datetime
from uuid import UUID, uuid4

os.environ["ENVIRONMENT"] = "test"
os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"] = "dr-english-main"
os.environ["AZURE_OPENAI_REALTIME_DEPLOYMENT_NAME"] = "dr-english-realtime"
os.environ["AZURE_OPENAI_TRANSCRIPTION_DEPLOYMENT_NAME"] = "dr-english-transcription"
os.environ["AZURE_OPENAI_TTS_DEPLOYMENT_NAME"] = "dr-english-tts"
os.environ["AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME"] = "dr-english-image"

from fastapi.testclient import TestClient  # noqa: E402

from app.core.security import get_current_user, hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.repository import get_repository  # noqa: E402
from app.schemas import CurrentUser  # noqa: E402


NOW = datetime(2026, 5, 17, tzinfo=UTC)


class FakeRepository:
    def __init__(self) -> None:
        self.user_id = uuid4()
        self.plan_id = uuid4()
        self.module_id = uuid4()
        self.session_id = uuid4()
        self.assessment_id = uuid4()
        self.feedback_id = uuid4()
        self.resource_id = uuid4()
        self.transcript_id = uuid4()
        self.password_hash = hash_password("secret123")

    def _user_profile(self) -> dict:
        return {
            "user": {
                "id": self.user_id,
                "email": "ana@example.com",
                "displayName": "Ana",
                "nativeLanguage": "Espanol",
                "country": "Peru",
                "timezone": "America/Lima",
                "isActive": True,
                "createdAt": NOW,
                "updatedAt": NOW,
            },
            "learner": {
                "id": uuid4(),
                "userId": self.user_id,
                "age": 32,
                "currentLevel": "A2",
                "targetLevel": "B2",
                "weeklyMinutes": 90,
                "correctionStyle": "mixed",
                "tutorStyle": "patient",
                "confidenceNotes": "Needs confidence",
                "learningGoals": ["meetings"],
                "avoidedTopics": [],
                "createdAt": NOW,
                "updatedAt": NOW,
            },
            "professional": {
                "id": uuid4(),
                "userId": self.user_id,
                "profession": "Software engineer",
                "industry": "Fintech",
                "roleTitle": "Backend developer",
                "workSituations": ["meetings"],
                "technicalVocabulary": ["API"],
                "recurringTasks": ["debugging"],
                "createdAt": NOW,
                "updatedAt": NOW,
            },
            "interests": ["music"],
        }

    def get_auth_user_by_email(self, email: str):
        if email != "ana@example.com":
            return None
        return {
            "id": self.user_id,
            "email": "ana@example.com",
            "password": self.password_hash,
            "isActive": True,
        }

    def _plan(self) -> dict:
        return {
            "id": self.plan_id,
            "userId": self.user_id,
            "title": "Plan",
            "cefrStart": "A2",
            "cefrTarget": "B2",
            "summary": "Practice professional English.",
            "isActive": True,
            "generatedByModel": "dr-english-main",
            "createdAt": NOW,
            "updatedAt": NOW,
            "modules": [
                {
                    "id": self.module_id,
                    "learningPlanId": self.plan_id,
                    "weekNumber": 1,
                    "title": "Intro",
                    "speakingGoal": "Introduce your role.",
                    "listeningGoal": "Understand basic questions.",
                    "grammarFocus": "Present simple.",
                    "professionalScenario": "Team meeting.",
                    "hobbyPrompt": "Talk about music.",
                    "createdAt": NOW,
                    "updatedAt": NOW,
                }
            ],
        }

    def _session(self, status: str = "active") -> dict:
        return {
            "id": self.session_id,
            "userId": self.user_id,
            "lessonId": None,
            "status": status,
            "startedAt": NOW,
            "endedAt": NOW if status == "completed" else None,
            "durationSeconds": 420 if status == "completed" else None,
            "nativeLanguageUsedSeconds": 20 if status == "completed" else 0,
            "emotionalCheckIn": {"energy": "medium"},
            "sessionMetadata": {},
            "createdAt": NOW,
            "updatedAt": NOW,
        }

    def _assessment(self) -> dict:
        return {
            "id": self.assessment_id,
            "userId": self.user_id,
            "sessionId": self.session_id,
            "cefrLevel": "A2",
            "fluencyScore": 65,
            "pronunciationScore": 60,
            "grammarScore": 62,
            "vocabularyScore": 68,
            "listeningScore": 70,
            "interactionScore": 72,
            "confidenceScore": 75,
            "evidence": {"sample": "short answer"},
            "nextActions": ["Practice meetings"],
            "modelName": "dr-english-main",
            "createdAt": NOW,
        }

    def create_user(self, payload):
        return self._user_profile()

    def get_user_profile(self, user_id: UUID):
        return self._user_profile()

    def update_user(self, user_id: UUID, payload):
        return self._user_profile()

    def update_learner_profile(self, user_id: UUID, payload):
        return self._user_profile()

    def update_professional_profile(self, user_id: UUID, payload):
        return self._user_profile()

    def create_learning_plan(self, payload):
        return self._plan()

    def get_learning_plan(self, plan_id: UUID):
        return self._plan()

    def get_active_learning_plan(self, user_id: UUID):
        return self._plan()

    def create_session(self, payload):
        return self._session()

    def complete_session(self, session_id: UUID, payload):
        return self._session(status="completed")

    def list_sessions(self, user_id: UUID, limit: int):
        return [self._session()]

    def create_transcript(self, session_id: UUID, payload):
        return {
            "id": self.transcript_id,
            "sessionId": self.session_id,
            "language": "en",
            "transcriptText": payload.transcriptText,
            "diarizedSegments": [],
            "wordCount": len(payload.transcriptText.split()),
            "createdAt": NOW,
        }

    def create_assessment(self, session_id: UUID, payload):
        return self._assessment()

    def get_latest_assessment(self, user_id: UUID):
        return self._assessment()

    def create_feedback_item(self, session_id: UUID, payload):
        return {
            "id": self.feedback_id,
            "sessionId": self.session_id,
            "assessmentId": payload.assessmentId,
            "title": payload.title,
            "originalText": payload.originalText,
            "improvedText": payload.improvedText,
            "explanationNativeLanguage": payload.explanationNativeLanguage,
            "category": payload.category,
            "severity": payload.severity,
            "createdAt": NOW,
        }

    def list_feedback(self, session_id: UUID):
        return [
            {
                "id": self.feedback_id,
                "sessionId": self.session_id,
                "assessmentId": None,
                "title": "Word order",
                "originalText": "I explain to client",
                "improvedText": "I explain it to the client",
                "explanationNativeLanguage": "Orden mas natural.",
                "category": "grammar",
                "severity": 2,
                "createdAt": NOW,
            }
        ]

    def create_resource(self, payload):
        return {
            "id": self.resource_id,
            "userId": payload.userId,
            "sessionId": payload.sessionId,
            "resourceType": payload.resourceType,
            "title": payload.title,
            "prompt": payload.prompt,
            "storageUrl": payload.storageUrl,
            "content": payload.content,
            "modelName": payload.modelName,
            "createdAt": NOW,
        }

    def list_resources(self, user_id: UUID, limit: int):
        return [
            {
                "id": self.resource_id,
                "userId": self.user_id,
                "sessionId": None,
                "resourceType": "image",
                "title": "Meeting scene",
                "prompt": "A team meeting",
                "storageUrl": None,
                "content": {},
                "modelName": "dr-english-image",
                "createdAt": NOW,
            }
        ]


fake_repo = FakeRepository()
app.dependency_overrides[get_repository] = lambda: fake_repo
app.dependency_overrides[get_current_user] = lambda: CurrentUser(id=fake_repo.user_id, email="ana@example.com")
client = TestClient(app)


def _registration_payload() -> dict:
    return {
        "email": "ana@example.com",
        "password": "secret123",
        "displayName": "Ana",
        "learner": {"age": 32, "currentLevel": "A2", "targetLevel": "B2"},
        "professional": {"profession": "Software engineer", "roleTitle": "Backend developer"},
        "interests": ["music"],
    }


def test_create_user_profile() -> None:
    response = client.post("/users", json=_registration_payload())

    assert response.status_code == 201
    assert response.json()["user"]["displayName"] == "Ana"


def test_user_registration_allows_anonymous_access_but_profile_read_requires_token() -> None:
    original_override = app.dependency_overrides.pop(get_current_user, None)
    anonymous_client = TestClient(app)

    try:
        register = anonymous_client.post("/users", json=_registration_payload())
        private_read = anonymous_client.get(f"/users/{fake_repo.user_id}")
    finally:
        if original_override is not None:
            app.dependency_overrides[get_current_user] = original_override

    assert register.status_code == 201
    assert private_read.status_code == 401


def test_login_and_refresh_return_jwt_pair() -> None:
    login = client.post("/auth/login", json={"email": "ana@example.com", "password": "secret123"})

    assert login.status_code == 200
    body = login.json()
    assert body["tokenType"] == "bearer"
    assert body["accessToken"]
    assert body["refreshToken"]

    refresh = client.post("/auth/refresh", json={"refreshToken": body["refreshToken"]})

    assert refresh.status_code == 200
    assert refresh.json()["accessToken"]


def test_login_rejects_invalid_password() -> None:
    response = client.post("/auth/login", json={"email": "ana@example.com", "password": "wrong"})

    assert response.status_code == 401


def test_create_learning_plan() -> None:
    response = client.post(
        "/learning-plans",
        json={
            "userId": str(fake_repo.user_id),
            "title": "Plan",
            "cefrStart": "A2",
            "cefrTarget": "B2",
            "summary": "Practice professional English.",
            "modules": [
                {
                    "weekNumber": 1,
                    "title": "Intro",
                    "speakingGoal": "Introduce your role.",
                    "listeningGoal": "Understand basic questions.",
                    "grammarFocus": "Present simple.",
                    "professionalScenario": "Team meeting.",
                }
            ],
        },
    )

    assert response.status_code == 201
    assert response.json()["modules"][0]["weekNumber"] == 1


def test_session_transcript_assessment_and_feedback() -> None:
    session = client.post("/sessions", json={"userId": str(fake_repo.user_id)}).json()
    session_id = session["id"]

    transcript = client.post(
        f"/sessions/{session_id}/transcripts",
        json={"transcriptText": "I explain the API to the client", "language": "en"},
    )
    assessment = client.post(
        f"/sessions/{session_id}/assessments",
        json={
            "cefrLevel": "A2",
            "fluencyScore": 65,
            "pronunciationScore": 60,
            "grammarScore": 62,
            "vocabularyScore": 68,
            "listeningScore": 70,
            "interactionScore": 72,
            "confidenceScore": 75,
        },
    )
    feedback = client.post(
        f"/sessions/{session_id}/feedback",
        json={
            "title": "Word order",
            "originalText": "I explain to client",
            "improvedText": "I explain it to the client",
            "explanationNativeLanguage": "Orden mas natural.",
            "category": "grammar",
            "severity": 2,
        },
    )

    assert transcript.status_code == 201
    assert assessment.status_code == 201
    assert feedback.status_code == 201


def test_dashboard_and_resources() -> None:
    resource = client.post(
        "/resources",
        json={
            "userId": str(fake_repo.user_id),
            "resourceType": "image",
            "title": "Meeting scene",
            "prompt": "A team meeting",
        },
    )
    dashboard = client.get(f"/users/{fake_repo.user_id}/dashboard")

    assert resource.status_code == 201
    assert dashboard.status_code == 200
    assert dashboard.json()["activePlan"]["title"] == "Plan"


def test_legacy_learning_plan_preview_still_works() -> None:
    response = client.post(
        "/learning-plan",
        json={
            "name": "Ana",
            "profession": "Software engineer",
            "role": "Backend developer",
            "currentLevel": "A2",
            "targetLevel": "B2",
        },
    )

    assert response.status_code == 200
    assert response.json()["cefrEstimate"] == "A2"
