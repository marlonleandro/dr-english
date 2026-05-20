from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.repository import Repository, get_repository
from app.schemas import LearningPlanCreate, LearningPlanResponse

router = APIRouter(prefix="/learning-plans", tags=["learning-plans"])


@router.post("", response_model=LearningPlanResponse, status_code=201)
async def create_learning_plan(payload: LearningPlanCreate, repo: Repository = Depends(get_repository)) -> dict:
    try:
        return repo.create_learning_plan(payload)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/{plan_id}", response_model=LearningPlanResponse)
async def get_learning_plan(plan_id: UUID, repo: Repository = Depends(get_repository)) -> dict:
    try:
        return repo.get_learning_plan(plan_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/users/{user_id}/active", response_model=LearningPlanResponse | None)
async def get_active_learning_plan(user_id: UUID, repo: Repository = Depends(get_repository)) -> dict | None:
    return repo.get_active_learning_plan(user_id)
