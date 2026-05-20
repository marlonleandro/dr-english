from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.repository import Repository, get_repository
from app.schemas import GeneratedResourceCreate, GeneratedResourceResponse

router = APIRouter(prefix="/resources", tags=["resources"])


@router.post("", response_model=GeneratedResourceResponse, status_code=201)
async def create_resource(payload: GeneratedResourceCreate, repo: Repository = Depends(get_repository)) -> dict:
    return repo.create_resource(payload)


@router.get("/users/{user_id}", response_model=list[GeneratedResourceResponse])
async def list_resources(
    user_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    repo: Repository = Depends(get_repository),
) -> list[dict]:
    return repo.list_resources(user_id, limit)
