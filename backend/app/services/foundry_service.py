from dataclasses import dataclass

from app.core.azure_openai import get_azure_openai_client
from app.core.settings import get_settings


@dataclass(frozen=True)
class FoundryDeploymentMap:
    text: str
    realtime: str
    transcription: str
    tts: str
    image: str
    model: str


def get_foundry_deployments() -> FoundryDeploymentMap:
    settings = get_settings()
    return FoundryDeploymentMap(
        text=settings.azure_openai_deployment_name,
        realtime=settings.realtime_deployment,
        transcription=settings.transcription_deployment,
        tts=settings.tts_deployment,
        image=settings.image_deployment,
        model=settings.azure_openai_model,
    )


def azure_openai_ready() -> bool:
    return get_settings().azure_openai_is_configured


def get_foundry_client():
    return get_azure_openai_client()
