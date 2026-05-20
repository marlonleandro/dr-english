from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DbSession
from sqlalchemy.orm import selectinload

from app.database import SessionLocal
from app.core.security import hash_password, verify_password
from app.models import (
    Assessment,
    FeedbackItem,
    GeneratedResource,
    LearnerInterest,
    LearnerProfile,
    LearningPlan,
    ProfessionalProfile,
    Session,
    Transcript,
    User,
    WeeklyModule,
)
from app.schemas import (
    AssessmentCreate,
    FeedbackItemCreate,
    GeneratedResourceCreate,
    LearnerProfileCreate,
    LearningPlanCreate,
    ProfessionalProfileCreate,
    SessionComplete,
    SessionCreate,
    TranscriptCreate,
    UserCreate,
    UserUpdate,
)


class Repository(Protocol):
    def get_auth_user_by_email(self, email: str) -> dict[str, Any] | None: ...
    def create_user(self, payload: UserCreate) -> dict[str, Any]: ...
    def get_user_profile(self, user_id: UUID) -> dict[str, Any]: ...
    def update_user(self, user_id: UUID, payload: UserUpdate) -> dict[str, Any]: ...
    def update_learner_profile(self, user_id: UUID, payload: LearnerProfileCreate) -> dict[str, Any]: ...
    def update_professional_profile(self, user_id: UUID, payload: ProfessionalProfileCreate) -> dict[str, Any]: ...
    def update_interests(self, user_id: UUID, interests: list[str]) -> dict[str, Any]: ...
    def change_password(self, user_id: UUID, current_password: str, new_password: str) -> None: ...
    def create_learning_plan(self, payload: LearningPlanCreate) -> dict[str, Any]: ...
    def get_learning_plan(self, plan_id: UUID) -> dict[str, Any]: ...
    def get_active_learning_plan(self, user_id: UUID) -> dict[str, Any] | None: ...
    def create_session(self, payload: SessionCreate) -> dict[str, Any]: ...
    def complete_session(self, session_id: UUID, payload: SessionComplete) -> dict[str, Any]: ...
    def get_session(self, session_id: UUID) -> dict[str, Any]: ...
    def get_session_transcript(self, session_id: UUID) -> str | None: ...
    def list_sessions(self, user_id: UUID, limit: int) -> list[dict[str, Any]]: ...
    def create_transcript(self, session_id: UUID, payload: TranscriptCreate) -> dict[str, Any]: ...
    def create_assessment(self, session_id: UUID, payload: AssessmentCreate) -> dict[str, Any]: ...
    def get_latest_assessment(self, user_id: UUID) -> dict[str, Any] | None: ...
    def create_feedback_item(self, session_id: UUID, payload: FeedbackItemCreate) -> dict[str, Any]: ...
    def list_feedback(self, session_id: UUID) -> list[dict[str, Any]]: ...
    def create_resource(self, payload: GeneratedResourceCreate) -> dict[str, Any]: ...
    def list_resources(self, user_id: UUID, limit: int) -> list[dict[str, Any]]: ...


def _not_found() -> None:
    raise LookupError("record_not_found")


def _user_dict(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "email": user.email,
        "displayName": user.display_name,
        "nativeLanguage": user.native_language,
        "country": user.country,
        "timezone": user.timezone,
        "isActive": user.is_active,
        "createdAt": user.created_at,
        "updatedAt": user.updated_at,
    }


def _learner_dict(profile: LearnerProfile | None) -> dict[str, Any] | None:
    if profile is None:
        return None
    return {
        "id": profile.id,
        "userId": profile.user_id,
        "age": profile.age,
        "currentLevel": profile.current_level,
        "targetLevel": profile.target_level,
        "weeklyMinutes": profile.weekly_minutes,
        "correctionStyle": profile.correction_style,
        "tutorStyle": profile.tutor_style,
        "confidenceNotes": profile.confidence_notes,
        "learningGoals": profile.learning_goals,
        "avoidedTopics": profile.avoided_topics,
        "createdAt": profile.created_at,
        "updatedAt": profile.updated_at,
    }


def _professional_dict(profile: ProfessionalProfile | None) -> dict[str, Any] | None:
    if profile is None:
        return None
    return {
        "id": profile.id,
        "userId": profile.user_id,
        "profession": profile.profession,
        "industry": profile.industry,
        "roleTitle": profile.role_title,
        "workSituations": profile.work_situations,
        "technicalVocabulary": profile.technical_vocabulary,
        "recurringTasks": profile.recurring_tasks,
        "createdAt": profile.created_at,
        "updatedAt": profile.updated_at,
    }


def _module_dict(module: WeeklyModule) -> dict[str, Any]:
    return {
        "id": module.id,
        "learningPlanId": module.learning_plan_id,
        "weekNumber": module.week_number,
        "title": module.title,
        "speakingGoal": module.speaking_goal,
        "listeningGoal": module.listening_goal,
        "grammarFocus": module.grammar_focus,
        "professionalScenario": module.professional_scenario,
        "hobbyPrompt": module.hobby_prompt,
        "createdAt": module.created_at,
        "updatedAt": module.updated_at,
    }


def _plan_dict(plan: LearningPlan) -> dict[str, Any]:
    modules = sorted(plan.modules, key=lambda item: item.week_number)
    return {
        "id": plan.id,
        "userId": plan.user_id,
        "title": plan.title,
        "cefrStart": plan.cefr_start,
        "cefrTarget": plan.cefr_target,
        "summary": plan.summary,
        "isActive": plan.is_active,
        "generatedByModel": plan.generated_by_model,
        "createdAt": plan.created_at,
        "updatedAt": plan.updated_at,
        "modules": [_module_dict(module) for module in modules],
    }


def _session_dict(session: Session) -> dict[str, Any]:
    return {
        "id": session.id,
        "userId": session.user_id,
        "lessonId": session.lesson_id,
        "status": session.status,
        "startedAt": session.started_at,
        "endedAt": session.ended_at,
        "durationSeconds": session.duration_seconds,
        "nativeLanguageUsedSeconds": session.native_language_used_seconds,
        "emotionalCheckIn": session.emotional_check_in,
        "sessionMetadata": session.session_metadata,
        "createdAt": session.created_at,
        "updatedAt": session.updated_at,
    }


def _assessment_dict(assessment: Assessment) -> dict[str, Any]:
    return {
        "id": assessment.id,
        "userId": assessment.user_id,
        "sessionId": assessment.session_id,
        "cefrLevel": assessment.cefr_level,
        "fluencyScore": assessment.fluency_score,
        "pronunciationScore": assessment.pronunciation_score,
        "grammarScore": assessment.grammar_score,
        "vocabularyScore": assessment.vocabulary_score,
        "listeningScore": assessment.listening_score,
        "interactionScore": assessment.interaction_score,
        "confidenceScore": assessment.confidence_score,
        "evidence": assessment.evidence,
        "nextActions": assessment.next_actions,
        "createdAt": assessment.created_at,
        "modelName": None,
    }


class SQLAlchemyRepository:
    def create_user(self, payload: UserCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            user = User(
                email=payload.email,
                password=hash_password(payload.password),
                display_name=payload.displayName,
                native_language=payload.nativeLanguage,
                country=payload.country,
                timezone=payload.timezone,
            )
            db.add(user)
            try:
                db.flush()
            except IntegrityError as error:
                db.rollback()
                raise ValueError("email_already_registered") from error
            self._set_learner(db, user.id, payload.learner)
            self._set_professional(db, user.id, payload.professional)
            self._replace_interests(db, user.id, payload.interests)
            db.commit()
            return self._profile(db, user.id)

    def get_auth_user_by_email(self, email: str) -> dict[str, Any] | None:
        with SessionLocal() as db:
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                return None
            return {
                "id": user.id,
                "email": user.email,
                "password": user.password,
                "isActive": user.is_active,
            }

    def get_user_profile(self, user_id: UUID) -> dict[str, Any]:
        with SessionLocal() as db:
            return self._profile(db, user_id)

    def update_user(self, user_id: UUID, payload: UserUpdate) -> dict[str, Any]:
        with SessionLocal() as db:
            user = self._get_user(db, user_id)
            data = payload.model_dump(exclude_unset=True)
            if "email" in data:
                user.email = data["email"]
            if "displayName" in data:
                user.display_name = data["displayName"]
            if "nativeLanguage" in data:
                user.native_language = data["nativeLanguage"]
            if "country" in data:
                user.country = data["country"]
            if "timezone" in data:
                user.timezone = data["timezone"]
            if "isActive" in data:
                user.is_active = data["isActive"]
            db.commit()
            return self._profile(db, user_id)

    def update_learner_profile(self, user_id: UUID, payload: LearnerProfileCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, user_id)
            self._set_learner(db, user_id, payload)
            db.commit()
            return self._profile(db, user_id)

    def update_professional_profile(self, user_id: UUID, payload: ProfessionalProfileCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, user_id)
            self._set_professional(db, user_id, payload)
            db.commit()
            return self._profile(db, user_id)

    def update_interests(self, user_id: UUID, interests: list[str]) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, user_id)
            self._replace_interests(db, user_id, interests)
            db.commit()
            return self._profile(db, user_id)

    def change_password(self, user_id: UUID, current_password: str, new_password: str) -> None:
        with SessionLocal() as db:
            user = self._get_user(db, user_id)
            if not verify_password(current_password, user.password):
                raise PermissionError("incorrect_current_password")
            user.password = hash_password(new_password)
            db.commit()

    def create_learning_plan(self, payload: LearningPlanCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, payload.userId)
            for existing in db.scalars(select(LearningPlan).where(LearningPlan.user_id == payload.userId, LearningPlan.is_active.is_(True))):
                existing.is_active = False
            plan = LearningPlan(
                user_id=payload.userId,
                title=payload.title,
                cefr_start=payload.cefrStart.value,
                cefr_target=payload.cefrTarget.value,
                summary=payload.summary,
                generated_by_model=payload.generatedByModel,
                modules=[
                    WeeklyModule(
                        week_number=module.weekNumber,
                        title=module.title,
                        speaking_goal=module.speakingGoal,
                        listening_goal=module.listeningGoal,
                        grammar_focus=module.grammarFocus,
                        professional_scenario=module.professionalScenario,
                        hobby_prompt=module.hobbyPrompt,
                    )
                    for module in payload.modules
                ],
            )
            db.add(plan)
            db.commit()
            db.refresh(plan)
            return _plan_dict(plan)

    def get_learning_plan(self, plan_id: UUID) -> dict[str, Any]:
        with SessionLocal() as db:
            plan = self._get_plan(db, plan_id)
            return _plan_dict(plan)

    def get_active_learning_plan(self, user_id: UUID) -> dict[str, Any] | None:
        with SessionLocal() as db:
            plan = db.scalars(
                select(LearningPlan)
                .options(selectinload(LearningPlan.modules))
                .where(LearningPlan.user_id == user_id, LearningPlan.is_active.is_(True))
                .order_by(desc(LearningPlan.created_at))
                .limit(1)
            ).first()
            return _plan_dict(plan) if plan else None

    def create_session(self, payload: SessionCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, payload.userId)
            session = Session(
                user_id=payload.userId,
                lesson_id=payload.lessonId,
                status=payload.status.value,
                started_at=db.scalar(select(func.now())),
                emotional_check_in=payload.emotionalCheckIn,
                session_metadata=payload.sessionMetadata,
            )
            db.add(session)
            db.commit()
            db.refresh(session)
            return _session_dict(session)

    def complete_session(self, session_id: UUID, payload: SessionComplete) -> dict[str, Any]:
        with SessionLocal() as db:
            session = self._get_session(db, session_id)
            session.status = "completed"
            session.ended_at = db.scalar(select(func.now()))
            session.duration_seconds = payload.durationSeconds
            session.native_language_used_seconds = payload.nativeLanguageUsedSeconds
            session.session_metadata = {**(session.session_metadata or {}), **payload.sessionMetadata}
            db.commit()
            db.refresh(session)
            return _session_dict(session)

    def get_session(self, session_id: UUID) -> dict[str, Any]:
        with SessionLocal() as db:
            session = self._get_session(db, session_id)
            return _session_dict(session)

    def get_session_transcript(self, session_id: UUID) -> str | None:
        with SessionLocal() as db:
            transcript = db.scalars(
                select(Transcript)
                .where(Transcript.session_id == session_id)
                .order_by(desc(Transcript.created_at))
                .limit(1)
            ).first()
            return transcript.transcript_text if transcript else None

    def list_sessions(self, user_id: UUID, limit: int) -> list[dict[str, Any]]:
        with SessionLocal() as db:
            sessions = db.scalars(
                select(Session).where(Session.user_id == user_id).order_by(desc(Session.created_at)).limit(limit)
            ).all()
            return [_session_dict(session) for session in sessions]

    def create_transcript(self, session_id: UUID, payload: TranscriptCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_session(db, session_id)
            transcript = Transcript(
                session_id=session_id,
                language=payload.language,
                transcript_text=payload.transcriptText,
                diarized_segments=payload.diarizedSegments,
                word_count=len(payload.transcriptText.split()),
            )
            db.add(transcript)
            db.commit()
            db.refresh(transcript)
            return {
                "id": transcript.id,
                "sessionId": transcript.session_id,
                "language": transcript.language,
                "transcriptText": transcript.transcript_text,
                "diarizedSegments": transcript.diarized_segments,
                "wordCount": transcript.word_count,
                "createdAt": transcript.created_at,
            }

    def create_assessment(self, session_id: UUID, payload: AssessmentCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            session = self._get_session(db, session_id)
            assessment = Assessment(
                user_id=session.user_id,
                session_id=session_id,
                cefr_level=payload.cefrLevel.value,
                fluency_score=payload.fluencyScore,
                pronunciation_score=payload.pronunciationScore,
                grammar_score=payload.grammarScore,
                vocabulary_score=payload.vocabularyScore,
                listening_score=payload.listeningScore,
                interaction_score=payload.interactionScore,
                confidence_score=payload.confidenceScore,
                evidence=payload.evidence,
                next_actions=payload.nextActions,
            )
            db.add(assessment)
            db.commit()
            db.refresh(assessment)
            return _assessment_dict(assessment)

    def get_latest_assessment(self, user_id: UUID) -> dict[str, Any] | None:
        with SessionLocal() as db:
            assessment = db.scalars(
                select(Assessment).where(Assessment.user_id == user_id).order_by(desc(Assessment.created_at)).limit(1)
            ).first()
            return _assessment_dict(assessment) if assessment else None

    def create_feedback_item(self, session_id: UUID, payload: FeedbackItemCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_session(db, session_id)
            feedback = FeedbackItem(
                session_id=session_id,
                assessment_id=payload.assessmentId,
                title=payload.title,
                original_text=payload.originalText,
                improved_text=payload.improvedText,
                explanation_native_language=payload.explanationNativeLanguage,
                category=payload.category,
                severity=payload.severity,
            )
            db.add(feedback)
            db.commit()
            db.refresh(feedback)
            return self._feedback_dict(feedback)

    def list_feedback(self, session_id: UUID) -> list[dict[str, Any]]:
        with SessionLocal() as db:
            feedback_items = db.scalars(
                select(FeedbackItem).where(FeedbackItem.session_id == session_id).order_by(FeedbackItem.created_at)
            ).all()
            return [self._feedback_dict(feedback) for feedback in feedback_items]

    def create_resource(self, payload: GeneratedResourceCreate) -> dict[str, Any]:
        with SessionLocal() as db:
            self._get_user(db, payload.userId)
            resource = GeneratedResource(
                user_id=payload.userId,
                session_id=payload.sessionId,
                resource_type=payload.resourceType.value,
                title=payload.title,
                prompt=payload.prompt,
                storage_url=payload.storageUrl,
                content=payload.content,
            )
            db.add(resource)
            db.commit()
            db.refresh(resource)
            return self._resource_dict(resource)

    def list_resources(self, user_id: UUID, limit: int) -> list[dict[str, Any]]:
        with SessionLocal() as db:
            resources = db.scalars(
                select(GeneratedResource).where(GeneratedResource.user_id == user_id).order_by(desc(GeneratedResource.created_at)).limit(limit)
            ).all()
            return [self._resource_dict(resource) for resource in resources]

    def _profile(self, db: DbSession, user_id: UUID) -> dict[str, Any]:
        user = self._get_user(db, user_id)
        learner = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
        professional = db.scalar(select(ProfessionalProfile).where(ProfessionalProfile.user_id == user_id))
        interests = db.scalars(select(LearnerInterest).where(LearnerInterest.user_id == user_id).order_by(LearnerInterest.topic)).all()
        return {
            "user": _user_dict(user),
            "learner": _learner_dict(learner),
            "professional": _professional_dict(professional),
            "interests": [interest.topic for interest in interests],
        }

    def _get_user(self, db: DbSession, user_id: UUID) -> User:
        user = db.get(User, user_id)
        if user is None:
            _not_found()
        return user

    def _get_plan(self, db: DbSession, plan_id: UUID) -> LearningPlan:
        plan = db.scalars(select(LearningPlan).options(selectinload(LearningPlan.modules)).where(LearningPlan.id == plan_id)).first()
        if plan is None:
            _not_found()
        return plan

    def _get_session(self, db: DbSession, session_id: UUID) -> Session:
        session = db.get(Session, session_id)
        if session is None:
            _not_found()
        return session

    def _set_learner(self, db: DbSession, user_id: UUID, payload: LearnerProfileCreate) -> None:
        profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
        if profile is None:
            profile = LearnerProfile(user_id=user_id)
            db.add(profile)
        profile.age = payload.age
        profile.current_level = payload.currentLevel.value
        profile.target_level = payload.targetLevel.value
        profile.weekly_minutes = payload.weeklyMinutes
        profile.correction_style = payload.correctionStyle.value
        profile.tutor_style = payload.tutorStyle.value
        profile.confidence_notes = payload.confidenceNotes
        profile.learning_goals = payload.learningGoals
        profile.avoided_topics = payload.avoidedTopics

    def _set_professional(self, db: DbSession, user_id: UUID, payload: ProfessionalProfileCreate) -> None:
        profile = db.scalar(select(ProfessionalProfile).where(ProfessionalProfile.user_id == user_id))
        if profile is None:
            profile = ProfessionalProfile(user_id=user_id)
            db.add(profile)
        profile.profession = payload.profession
        profile.industry = payload.industry
        profile.role_title = payload.roleTitle
        profile.work_situations = payload.workSituations
        profile.technical_vocabulary = payload.technicalVocabulary
        profile.recurring_tasks = payload.recurringTasks

    def _replace_interests(self, db: DbSession, user_id: UUID, interests: list[str]) -> None:
        for interest in db.scalars(select(LearnerInterest).where(LearnerInterest.user_id == user_id)):
            db.delete(interest)
        for topic in interests:
            if topic.strip():
                db.add(LearnerInterest(user_id=user_id, topic=topic.strip()))

    def _feedback_dict(self, feedback: FeedbackItem) -> dict[str, Any]:
        return {
            "id": feedback.id,
            "sessionId": feedback.session_id,
            "assessmentId": feedback.assessment_id,
            "title": feedback.title,
            "originalText": feedback.original_text,
            "improvedText": feedback.improved_text,
            "explanationNativeLanguage": feedback.explanation_native_language,
            "category": feedback.category,
            "severity": feedback.severity,
            "createdAt": feedback.created_at,
        }

    def _resource_dict(self, resource: GeneratedResource) -> dict[str, Any]:
        return {
            "id": resource.id,
            "userId": resource.user_id,
            "sessionId": resource.session_id,
            "resourceType": resource.resource_type,
            "title": resource.title,
            "prompt": resource.prompt,
            "storageUrl": resource.storage_url,
            "content": resource.content,
            "createdAt": resource.created_at,
        }


repository = SQLAlchemyRepository()


def get_repository() -> Repository:
    return repository
