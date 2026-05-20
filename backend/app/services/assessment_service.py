import json
import logging
from typing import Any

from app.core.settings import get_settings
from app.schemas import AssessmentCreate, CefrLevel, FeedbackItem, LearnerProfile, SessionReport
from app.services.foundry_service import get_foundry_deployments

logger = logging.getLogger(__name__)


def create_session_report(profile: LearnerProfile) -> SessionReport:
    role = profile.role or "tu rol"

    return SessionReport(
        minutes=7,
        fluencyScore=64,
        listeningScore=70,
        confidenceScore=76,
        nextPractice=f"Prepara una respuesta de 30 segundos sobre una responsabilidad clave de {role}.",
        feedback=[
            FeedbackItem(
                title="Mas claridad profesional",
                original="I work in many tasks.",
                improved="I work on several tasks, including planning, support, and communication.",
                explanation="La version mejorada suena mas especifica y profesional.",
            ),
            FeedbackItem(
                title="Pedir aclaracion",
                original="Repeat please.",
                improved="Could you repeat that, please?",
                explanation="Esta forma es mas natural y educada en reuniones.",
            ),
        ],
    )


def _build_cefr_prompt(transcript: str, profile: dict[str, Any]) -> str:
    learner = profile.get("learner") or {}
    professional = profile.get("professional") or {}
    user = profile.get("user") or {}
    return "\n".join([
        "You are an expert English language assessor aligned with CEFR standards.",
        "Analyze the transcript below and return a CEFR assessment as JSON only.",
        "",
        "LEARNER CONTEXT:",
        f"Profession: {professional.get('profession') or 'professional'}",
        f"Role: {professional.get('roleTitle') or 'professional'}",
        f"Native language: {user.get('nativeLanguage') or 'Spanish'}",
        f"Self-reported level: {learner.get('currentLevel') or 'A2'}",
        f"Target level: {learner.get('targetLevel') or 'B2'}",
        "",
        "TRANSCRIPT:",
        transcript[:4000],
        "",
        "Score each dimension 0-100 (0=lowest, 100=native-level). Required JSON fields:",
        "cefrLevel (A1/A2/B1/B2/C1/C2),",
        "fluencyScore, pronunciationScore, grammarScore, vocabularyScore,",
        "listeningScore, interactionScore, confidenceScore,",
        "evidence (object with keys: strengths, weaknesses, notable_examples — each an array of strings),",
        "nextActions (array of exactly 3 specific practice tasks).",
        "",
        "Return ONLY valid JSON with all required fields.",
    ])


def _clamp(value: Any, default: int = 50) -> int:
    try:
        return max(0, min(100, int(value)))
    except (TypeError, ValueError):
        return default


def _stub_assessment(profile: dict[str, Any]) -> AssessmentCreate:
    learner = profile.get("learner") or {}
    level_str = str(learner.get("currentLevel") or "A2").upper()
    try:
        cefr = CefrLevel(level_str)
    except ValueError:
        cefr = CefrLevel.A2
    return AssessmentCreate(
        cefrLevel=cefr,
        fluencyScore=60,
        pronunciationScore=58,
        grammarScore=62,
        vocabularyScore=65,
        listeningScore=68,
        interactionScore=60,
        confidenceScore=64,
        evidence={
            "note": "stub — Azure OpenAI not configured",
            "strengths": ["Professional context understood"],
            "weaknesses": ["Limited sentence variety detected"],
            "notable_examples": [],
        },
        nextActions=[
            "Practica describir tus responsabilidades en 3 oraciones completas",
            "Usa conectores: however, therefore, as a result, in addition",
            "Reduce muletillas pausando en lugar de 'um' o 'eh'",
        ],
        modelName="stub",
    )


async def evaluate_cefr(
    transcript_text: str,
    profile: dict[str, Any],
) -> tuple[AssessmentCreate, bool]:
    """Evaluate CEFR level from a transcript using Azure OpenAI.

    Returns (AssessmentCreate, is_stub).
    is_stub=True when AI was not available and a rule-based fallback was used.
    """
    settings = get_settings()
    if not settings.azure_openai_is_configured:
        return (_stub_assessment(profile), True)

    try:
        from app.core.azure_openai import get_async_azure_openai_client

        client = get_async_azure_openai_client()
        deployment = get_foundry_deployments().text

        response = await client.chat.completions.create(
            model=deployment,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert English language assessor. Respond with valid JSON only.",
                },
                {"role": "user", "content": _build_cefr_prompt(transcript_text, profile)},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=900,
        )

        raw: dict[str, Any] = json.loads(response.choices[0].message.content)
        learner = profile.get("learner") or {}
        cefr_str = str(raw.get("cefrLevel") or learner.get("currentLevel") or "A2").upper()
        try:
            cefr = CefrLevel(cefr_str)
        except ValueError:
            cefr = CefrLevel.A2

        assessment = AssessmentCreate(
            cefrLevel=cefr,
            fluencyScore=_clamp(raw.get("fluencyScore")),
            pronunciationScore=_clamp(raw.get("pronunciationScore")),
            grammarScore=_clamp(raw.get("grammarScore")),
            vocabularyScore=_clamp(raw.get("vocabularyScore")),
            listeningScore=_clamp(raw.get("listeningScore")),
            interactionScore=_clamp(raw.get("interactionScore")),
            confidenceScore=_clamp(raw.get("confidenceScore")),
            evidence=raw.get("evidence") or {},
            nextActions=raw.get("nextActions") or [],
            modelName=deployment,
        )
        return (assessment, False)

    except Exception:
        logger.exception("evaluate_cefr: AI call failed, falling back to stub")
        return (_stub_assessment(profile), True)

