from fastapi import APIRouter
from app.schemas import LearnerProfile, LearningPlan
from app.services.curriculum_service import create_learning_plan

router = APIRouter(prefix="/learning-plan", tags=["learning-plan"])


@router.post("", response_model=LearningPlan)
async def learning_plan(profile: LearnerProfile) -> LearningPlan:
    return create_learning_plan(profile)
