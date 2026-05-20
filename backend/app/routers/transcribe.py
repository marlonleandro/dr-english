from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from app.schemas import TranscribeResponse
from app.services.transcription_service import transcribe_audio

router = APIRouter(prefix="/transcribe", tags=["transcribe"])

_ALLOWED_CONTENT_TYPES = {
    "audio/webm",
    "audio/mp4",
    "audio/mpeg",
    "audio/ogg",
    "audio/wav",
    "audio/x-wav",
    "video/webm",
    "application/octet-stream",  # some clients send this for binary audio
}


@router.post("", response_model=TranscribeResponse)
async def transcribe(
    file: UploadFile = File(..., description="Audio file (webm, mp4, mp3, wav, ogg)"),
    language: str | None = Query(default=None, description="BCP-47 language code hint, e.g. 'en'"),
) -> dict:
    """Transcribe an uploaded audio file using Azure OpenAI.

    Returns the transcript text and a flag indicating whether the result
    is a development stub (when Azure OpenAI is not configured).
    """
    if file.content_type and file.content_type not in _ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported media type: {file.content_type}. Accepted: webm, mp4, mp3, wav, ogg.",
        )

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=422, detail="Audio file is empty.")

    try:
        text, is_stub = await transcribe_audio(
            audio_bytes,
            filename=file.filename or "audio.webm",
            language=language,
        )
        return {"text": text, "isStub": is_stub}
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Transcription service error. Please try again.",
        ) from error
