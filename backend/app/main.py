from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.security import get_current_user
from app.core.settings import get_settings
from app.database import close_pool, open_pool
from app.routers.assessments import router as assessments_router
from app.routers.auth import router as auth_router
from app.routers.learning_plan import router as learning_plan_router
from app.routers.learning_plans import router as learning_plans_router
from app.routers.resources import router as resources_router
from app.routers.session import router as session_router
from app.routers.sessions import router as sessions_router
from app.routers.transcribe import router as transcribe_router
from app.routers.users import router as users_router

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    if settings.environment != "test":
        open_pool()
    yield
    if settings.environment != "test":
        close_pool()


app = FastAPI(
    title="Dr. English API",
    version="0.1.0",
    description="Backend for the Dr. English mobile learning experience.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

protected = [Depends(get_current_user)]

app.include_router(auth_router)
app.include_router(learning_plan_router, dependencies=protected)
app.include_router(learning_plans_router, dependencies=protected)
app.include_router(session_router, dependencies=protected)
app.include_router(sessions_router, dependencies=protected)
app.include_router(assessments_router, dependencies=protected)
app.include_router(resources_router, dependencies=protected)
app.include_router(transcribe_router, dependencies=protected)
app.include_router(users_router)


@app.get("/health")
async def health() -> dict[str, str | bool]:
    return {"ok": True, "service": "dr-english-api"}
