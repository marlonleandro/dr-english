from uuid import UUID

from fastapi import APIRouter, Depends

from app.repository import Repository, get_repository
from app.schemas import AssessmentResponse

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.get("/users/{user_id}/latest", response_model=AssessmentResponse | None)
async def get_latest_assessment(user_id: UUID, repo: Repository = Depends(get_repository)) -> dict | None:
    return repo.get_latest_assessment(user_id)
