from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from app.repository import Repository, get_repository
from app.schemas import (
    AssessmentCreate,
    AssessmentResponse,
    DiagnoseRequest,
    DiagnoseResponse,
    FeedbackItemCreate,
    FeedbackItemResponse,
    SessionComplete,
    SessionCreate,
    SessionResponse,
    TranscriptCreate,
    TranscriptResponse,
)
from app.services.assessment_service import evaluate_cefr
from app.services.curriculum_service import generate_plan_with_ai

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(payload: SessionCreate, repo: Repository = Depends(get_repository)) -> dict:
    return repo.create_session(payload)


@router.patch("/{session_id}/complete", response_model=SessionResponse)
async def complete_session(
    session_id: UUID,
    payload: SessionComplete,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.complete_session(session_id, payload)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/users/{user_id}", response_model=list[SessionResponse])
async def list_user_sessions(
    user_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    repo: Repository = Depends(get_repository),
) -> list[dict]:
    return repo.list_sessions(user_id, limit)


@router.post("/{session_id}/transcripts", response_model=TranscriptResponse, status_code=201)
async def create_transcript(
    session_id: UUID,
    payload: TranscriptCreate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.create_transcript(session_id, payload)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/{session_id}/assessments", response_model=AssessmentResponse, status_code=201)
async def create_assessment(
    session_id: UUID,
    payload: AssessmentCreate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.create_assessment(session_id, payload)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/{session_id}/feedback", response_model=FeedbackItemResponse, status_code=201)
async def create_feedback_item(
    session_id: UUID,
    payload: FeedbackItemCreate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.create_feedback_item(session_id, payload)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/{session_id}/feedback", response_model=list[FeedbackItemResponse])
async def list_feedback(session_id: UUID, repo: Repository = Depends(get_repository)) -> list[dict]:
    return repo.list_feedback(session_id)


@router.post("/{session_id}/diagnose", response_model=DiagnoseResponse, status_code=201)
async def diagnose_session(
    session_id: UUID,
    payload: DiagnoseRequest,
    repo: Repository = Depends(get_repository),
) -> dict:
    """Orchestrate the diagnostic flow for a session.

    Steps:
    1. Resolve transcript: uses payload.transcriptText or reads latest transcript from DB.
    2. Load user profile.
    3. Evaluate CEFR via Azure OpenAI (falls back to stub when not configured).
    4. Persist the assessment.
    5. Generate personalized learning plan via Azure OpenAI (falls back to stub).
    6. Persist the plan (deactivates any previous active plan).
    7. Return assessment + plan + isStub flag.
    """
    # 1. Resolve transcript
    transcript_text = payload.transcriptText
    if not transcript_text:
        transcript_text = repo.get_session_transcript(session_id)
    if not transcript_text:
        raise HTTPException(
            status_code=422,
            detail="No transcript available. Save a transcript first or provide transcriptText in the request body.",
        )

    # 2. Load session + user profile
    try:
        session_data = repo.get_session(session_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    user_id = session_data["userId"]
    try:
        profile = repo.get_user_profile(user_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    # 3 + 4. Evaluate CEFR and persist
    assessment_create, is_assessment_stub = await evaluate_cefr(transcript_text, profile)
    try:
        saved_assessment = repo.create_assessment(session_id, assessment_create)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    # 5 + 6. Generate plan and persist
    plan_create, is_plan_stub = await generate_plan_with_ai(profile, saved_assessment)
    saved_plan = repo.create_learning_plan(plan_create)

    return {
        "assessment": saved_assessment,
        "plan": saved_plan,
        "isStub": is_assessment_stub or is_plan_stub,
    }
