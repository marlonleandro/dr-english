from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import get_current_user
from app.repository import Repository, get_repository
from app.schemas import (
    ChangePasswordRequest,
    DashboardResponse,
    InterestsUpdate,
    LearnerProfileCreate,
    LearningPlanResponse,
    ProfessionalProfileCreate,
    UserCreate,
    UserProfileResponse,
    UserUpdate,
)
from app.services.curriculum_service import generate_plan_for_profile

router = APIRouter(prefix="/users", tags=["users"])


def _not_found(error: LookupError) -> HTTPException:
    return HTTPException(status_code=404, detail=str(error))


@router.post("", response_model=UserProfileResponse, status_code=201)
async def create_user(payload: UserCreate, repo: Repository = Depends(get_repository)) -> dict:
    try:
        return repo.create_user(payload)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


auth_dependency = Depends(get_current_user)


@router.get("/{user_id}", response_model=UserProfileResponse, dependencies=[auth_dependency])
async def get_user(user_id: UUID, repo: Repository = Depends(get_repository)) -> dict:
    try:
        return repo.get_user_profile(user_id)
    except LookupError as error:
        raise _not_found(error) from error


@router.patch("/{user_id}", response_model=UserProfileResponse, dependencies=[auth_dependency])
async def update_user(user_id: UUID, payload: UserUpdate, repo: Repository = Depends(get_repository)) -> dict:
    try:
        return repo.update_user(user_id, payload)
    except LookupError as error:
        raise _not_found(error) from error


@router.put("/{user_id}/learner-profile", response_model=UserProfileResponse, dependencies=[auth_dependency])
async def update_learner_profile(
    user_id: UUID,
    payload: LearnerProfileCreate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.update_learner_profile(user_id, payload)
    except LookupError as error:
        raise _not_found(error) from error


@router.put("/{user_id}/professional-profile", response_model=UserProfileResponse, dependencies=[auth_dependency])
async def update_professional_profile(
    user_id: UUID,
    payload: ProfessionalProfileCreate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.update_professional_profile(user_id, payload)
    except LookupError as error:
        raise _not_found(error) from error


@router.get("/{user_id}/dashboard", response_model=DashboardResponse, dependencies=[auth_dependency])
async def get_dashboard(user_id: UUID, repo: Repository = Depends(get_repository)) -> dict:
    try:
        profile = repo.get_user_profile(user_id)
    except LookupError as error:
        raise _not_found(error) from error

    return {
        "profile": profile,
        "activePlan": repo.get_active_learning_plan(user_id),
        "latestAssessment": repo.get_latest_assessment(user_id),
        "recentSessions": repo.list_sessions(user_id, limit=5),
    }


@router.put("/{user_id}/interests", response_model=UserProfileResponse, dependencies=[auth_dependency])
async def update_interests(
    user_id: UUID,
    payload: InterestsUpdate,
    repo: Repository = Depends(get_repository),
) -> dict:
    try:
        return repo.update_interests(user_id, payload.interests)
    except LookupError as error:
        raise _not_found(error) from error


@router.post("/{user_id}/generate-plan", response_model=LearningPlanResponse, status_code=201, dependencies=[auth_dependency])
async def generate_plan(user_id: UUID, repo: Repository = Depends(get_repository)) -> dict:
    try:
        profile = repo.get_user_profile(user_id)
    except LookupError as error:
        raise _not_found(error) from error
    plan_create = generate_plan_for_profile(profile)
    return repo.create_learning_plan(plan_create)


@router.patch("/{user_id}/password", status_code=204, dependencies=[auth_dependency])
async def change_password(
    user_id: UUID,
    payload: ChangePasswordRequest,
    repo: Repository = Depends(get_repository),
) -> None:
    try:
        repo.change_password(user_id, payload.currentPassword, payload.newPassword)
    except LookupError as error:
        raise _not_found(error) from error
    except PermissionError as error:
        raise HTTPException(status_code=400, detail="Incorrect current password") from error
