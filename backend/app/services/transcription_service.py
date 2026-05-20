import io
import logging
from typing import Any

from app.core.settings import get_settings
from app.services.foundry_service import get_foundry_deployments

logger = logging.getLogger(__name__)


async def transcribe_audio(
    audio_bytes: bytes,
    filename: str = "audio.webm",
    language: str | None = None,
) -> tuple[str, bool]:
    """Transcribe audio using the Azure OpenAI transcription deployment.

    Returns (transcript_text, is_stub).
    - is_stub=True when Azure OpenAI is not configured (development fallback).
    - Raises RuntimeError on API failure so callers can convert to HTTP 502.
    """
    settings = get_settings()
    if not settings.azure_openai_is_configured:
        return (
            "[Transcripcion no disponible — Azure OpenAI no configurado en este entorno]",
            True,
        )

    from app.core.azure_openai import get_async_azure_openai_client

    client = get_async_azure_openai_client()
    deployment = get_foundry_deployments().transcription

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename  # openai SDK uses .name for content-type detection

    try:
        kwargs: dict[str, Any] = {"model": deployment, "file": audio_file}
        if language:
            kwargs["language"] = language

        response = await client.audio.transcriptions.create(**kwargs)
        return (response.text, False)

    except Exception:
        logger.exception("transcribe_audio: API call failed for deployment=%s", deployment)
        raise
