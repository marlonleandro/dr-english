from app.core.settings import get_settings
from app.schemas import LearnerProfile, RealtimeSessionResponse
from app.services.foundry_service import get_foundry_deployments


def build_tutor_instructions(profile: LearnerProfile) -> str:
    profession = profile.profession or "professional"
    return "\n".join(
        [
            "You are Dr. English, an empathetic English speaking and listening tutor for adult professionals.",
            f"The learner is a {profession} with estimated level {profile.currentLevel.value}.",
            "Speak mostly in English with clear, natural pacing.",
            (
                f"Use {profile.nativeLanguage} only when the learner is blocked, frustrated, explicitly asks for it, "
                "or needs a concise explanation of an important error."
            ),
            "Correct gently. Prefer short recasts during conversation and a clear summary at the end.",
            f"Tutor style preference: {profile.tutorStyle}.",
            "Keep the conversation focused on professional scenarios, hobbies, and confidence-building practice.",
        ]
    )


async def create_realtime_session(profile: LearnerProfile) -> RealtimeSessionResponse:
    settings = get_settings()
    instructions = build_tutor_instructions(profile)
    deployment = get_foundry_deployments().realtime

    if not settings.azure_openai_is_configured:
        return RealtimeSessionResponse(
            model=deployment,
            voice="cedar",
            instructions=instructions,
            status="stub",
            message="Azure OpenAI settings are not configured. Returning a development stub.",
        )

    return RealtimeSessionResponse(
        model=deployment,
        voice="cedar",
        instructions=instructions,
        status="ready",
        message="Realtime session creation will use AzureOpenAI / Microsoft Foundry in the next implementation step.",
    )
