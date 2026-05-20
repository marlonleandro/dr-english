from fastapi import APIRouter
from app.schemas import RealtimeSessionRequest, RealtimeSessionResponse, SessionReport, SessionReportRequest
from app.services.assessment_service import create_session_report
from app.services.realtime_service import create_realtime_session

router = APIRouter(prefix="/session", tags=["session"])


@router.post("/report", response_model=SessionReport)
async def session_report(payload: SessionReportRequest) -> SessionReport:
    return create_session_report(payload.profile)


@router.post("/realtime", response_model=RealtimeSessionResponse)
async def realtime_session(payload: RealtimeSessionRequest) -> RealtimeSessionResponse:
    return await create_realtime_session(payload.profile)
