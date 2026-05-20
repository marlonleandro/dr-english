import json
import logging
from typing import Any
from uuid import UUID

from app.core.settings import get_settings
from app.schemas import CefrLevel, LearnerProfile, LearningPlan, LearningPlanCreate, WeeklyModule, WeeklyModuleCreate
from app.services.foundry_service import get_foundry_deployments

logger = logging.getLogger(__name__)


def create_learning_plan(profile: LearnerProfile) -> LearningPlan:
    profession = profile.profession or "tu profesion"
    hobby = profile.hobbies[0] if profile.hobbies else "un hobby personal"

    return LearningPlan(
        cefrEstimate=profile.currentLevel,
        confidence=72,
        summary=(
            f"Dr. English empezara con conversaciones simples sobre {profession}, "
            "luego subira la dificultad hacia reuniones, explicaciones tecnicas "
            "y opiniones profesionales."
        ),
        modules=[
            WeeklyModule(
                week=1,
                title="Presentarte con seguridad",
                speakingGoal=f"Explicar quien eres, que haces y que problema resuelves como profesional de {profession}.",
                listeningGoal="Entender preguntas lentas sobre tu trabajo y responder con frases completas.",
                grammarFocus="Presente simple y conectores basicos.",
                professionalScenario="Una llamada corta de presentacion con un colega extranjero.",
                hobbyPrompt=f"Hablar de {hobby} para practicar respuestas naturales.",
            ),
            WeeklyModule(
                week=2,
                title="Describir tareas y problemas",
                speakingGoal="Contar prioridades, bloqueos y avances sin traducir palabra por palabra.",
                listeningGoal="Reconocer instrucciones y pedidos frecuentes en contexto laboral.",
                grammarFocus="Pasado simple y frases para pedir aclaracion.",
                professionalScenario="Una reunion de seguimiento con preguntas inesperadas.",
                hobbyPrompt="Comparar una rutina de trabajo con una rutina personal.",
            ),
            WeeklyModule(
                week=3,
                title="Opinar y justificar",
                speakingGoal="Dar una opinion breve y defenderla con una razon clara.",
                listeningGoal="Captar contraste, acuerdo y desacuerdo en conversaciones reales.",
                grammarFocus="Modal verbs: should, could, would.",
                professionalScenario="Elegir una solucion y explicar el por que.",
                hobbyPrompt="Recomendar una actividad o recurso a otra persona.",
            ),
        ],
    )


def generate_plan_for_profile(profile: dict[str, Any]) -> LearningPlanCreate:
    """Build a personalized initial plan from a stored DB user profile dict.

    Content is rule-based (stub). Azure OpenAI integration replaces this in Phase 3.
    """
    learner: dict[str, Any] = profile.get("learner") or {}
    professional: dict[str, Any] = profile.get("professional") or {}
    user: dict[str, Any] = profile.get("user") or {}
    interests: list[str] = profile.get("interests") or []

    user_id: UUID = user["id"]
    current_level: str = learner.get("currentLevel") or "A2"
    target_level: str = learner.get("targetLevel") or "B2"
    profession: str = professional.get("profession") or "profesional"
    role: str = professional.get("roleTitle") or profession
    industry: str = professional.get("industry") or ""
    work_situations: list[str] = professional.get("workSituations") or []
    hobby: str = interests[0] if interests else "un tema de tu interes"
    primary_situation: str = work_situations[0] if work_situations else "reuniones de trabajo"
    industry_context: str = f" en la industria {industry}" if industry else ""

    return LearningPlanCreate(
        userId=user_id,
        title=f"Plan personalizado para {role} — {current_level} hacia {target_level}",
        cefrStart=CefrLevel(current_level),
        cefrTarget=CefrLevel(target_level),
        generatedByModel="stub-curriculum-v1",
        summary=(
            f"Dr. English diseño este plan para ayudarte como {role}{industry_context} "
            f"a avanzar de {current_level} a {target_level}. "
            f"Cada semana combina situaciones reales de {primary_situation}, "
            f"vocabulario tecnico y practica con {hobby}."
        ),
        modules=[
            WeeklyModuleCreate(
                weekNumber=1,
                title="Presentarte con seguridad",
                speakingGoal=(
                    f"Explicar quien eres, que haces como {role} y cual es tu valor en el equipo."
                ),
                listeningGoal="Comprender preguntas lentas sobre tu trabajo y responder con frases completas.",
                grammarFocus="Presente simple y conectores basicos: and, but, so, because.",
                professionalScenario=f"Llamada corta de presentacion con un colega extranjero en el contexto de {primary_situation}.",
                hobbyPrompt=f"Describir {hobby} usando al menos tres adjetivos en ingles.",
            ),
            WeeklyModuleCreate(
                weekNumber=2,
                title="Describir tareas y problemas",
                speakingGoal="Explicar prioridades, bloqueos y avances sin traducir palabra por palabra.",
                listeningGoal="Reconocer instrucciones y pedidos frecuentes en contexto laboral.",
                grammarFocus="Pasado simple y frases para pedir aclaracion: Could you repeat that? What do you mean by...?",
                professionalScenario=f"Reunion de seguimiento con preguntas inesperadas sobre tu trabajo como {role}.",
                hobbyPrompt=f"Comparar una rutina de trabajo con tu rutina cuando practicas {hobby}.",
            ),
            WeeklyModuleCreate(
                weekNumber=3,
                title="Opinar y justificar",
                speakingGoal="Dar una opinion breve y defenderla con una razon clara.",
                listeningGoal="Captar contraste, acuerdo y desacuerdo en conversaciones reales.",
                grammarFocus="Verbos modales: should, could, would.",
                professionalScenario=f"Debatir una decision como {role}: elegir una opcion y explicar el por que.",
                hobbyPrompt=f"Recomendar {hobby} a alguien que no lo conoce.",
            ),
            WeeklyModuleCreate(
                weekNumber=4,
                title="Conversacion fluida y confianza",
                speakingGoal="Sostener una conversacion de 3 minutos sin pausas largas ni bloqueos.",
                listeningGoal="Comprender un audio a velocidad natural sobre un tema laboral.",
                grammarFocus="Preguntas de seguimiento y reformulacion: So what you're saying is...?",
                professionalScenario=f"Simulacion de {primary_situation}: presenta un avance o propuesta.",
                hobbyPrompt=f"Contar una anecdota relacionada con {hobby} usando pasado y presente.",
            ),
        ],
    )


def _build_plan_prompt(profile: dict[str, Any], assessment: dict[str, Any]) -> str:
    learner = profile.get("learner") or {}
    professional = profile.get("professional") or {}
    user = profile.get("user") or {}
    interests: list[str] = profile.get("interests") or []
    evidence = assessment.get("evidence") or {}
    strengths: list[str] = evidence.get("strengths") or []
    weaknesses: list[str] = evidence.get("weaknesses") or []
    next_actions: list[str] = assessment.get("nextActions") or []
    work_situations: list[str] = professional.get("workSituations") or []
    cefr_level = str(assessment.get("cefrLevel") or learner.get("currentLevel") or "A2")
    target_level = str(learner.get("targetLevel") or "B2")

    return "\n".join([
        "Create a 4-week personalized English learning plan for an adult professional.",
        "Return ONLY valid JSON.",
        "",
        "LEARNER PROFILE:",
        f"Profession: {professional.get('profession') or 'professional'}",
        f"Role: {professional.get('roleTitle') or 'professional'}",
        f"Industry: {professional.get('industry') or 'not specified'}",
        f"Native language: {user.get('nativeLanguage') or 'Spanish'}",
        f"Assessed CEFR level: {cefr_level}",
        f"Target level: {target_level}",
        f"Work situations: {', '.join(work_situations) if work_situations else 'general professional context'}",
        f"Personal interests: {', '.join(interests) if interests else 'not specified'}",
        "",
        "ASSESSMENT RESULTS:",
        f"Strengths: {', '.join(strengths) if strengths else 'not available'}",
        f"Priority improvement areas: {', '.join(weaknesses) if weaknesses else 'general improvement'}",
        f"Recommended next actions: {', '.join(next_actions[:3]) if next_actions else 'general practice'}",
        "",
        "Required JSON structure:",
        '{"title": "...", "summary": "...", "modules": [',
        '  {"weekNumber": 1, "title": "...", "speakingGoal": "...", "listeningGoal": "...",',
        '   "grammarFocus": "...", "professionalScenario": "...", "hobbyPrompt": "..."},',
        "  ... exactly 4 modules total",
        "]}",
        "",
        "Make modules specific to the learner's profession, role, and interests.",
        "Progress from basic (week 1) to confident interaction (week 4).",
    ])


def _parse_ai_plan(
    raw: dict[str, Any],
    profile: dict[str, Any],
    assessment: dict[str, Any],
    deployment: str,
) -> LearningPlanCreate:
    user = profile.get("user") or {}
    learner = profile.get("learner") or {}
    user_id: UUID = user["id"]
    cefr_str = str(assessment.get("cefrLevel") or learner.get("currentLevel") or "A2").upper()
    target_str = str(learner.get("targetLevel") or "B2").upper()

    try:
        cefr_start = CefrLevel(cefr_str)
    except ValueError:
        cefr_start = CefrLevel.A2
    try:
        cefr_target = CefrLevel(target_str)
    except ValueError:
        cefr_target = CefrLevel.B2

    raw_modules = raw.get("modules") or []
    modules: list[WeeklyModuleCreate] = []
    for i, m in enumerate(raw_modules, start=1):
        if not isinstance(m, dict):
            continue
        try:
            modules.append(
                WeeklyModuleCreate(
                    weekNumber=int(m.get("weekNumber") or i),
                    title=str(m.get("title") or f"Semana {i}"),
                    speakingGoal=str(m.get("speakingGoal") or ""),
                    listeningGoal=str(m.get("listeningGoal") or ""),
                    grammarFocus=str(m.get("grammarFocus") or ""),
                    professionalScenario=str(m.get("professionalScenario") or ""),
                    hobbyPrompt=m.get("hobbyPrompt") or None,
                )
            )
        except Exception:
            logger.warning("_parse_ai_plan: skipping malformed module index=%d", i)
            continue

    if not modules:
        logger.warning("_parse_ai_plan: no valid modules parsed, falling back to stub plan")
        return generate_plan_for_profile(profile)

    return LearningPlanCreate(
        userId=user_id,
        title=str(raw.get("title") or f"Plan Dr. English — {cefr_start.value} hacia {cefr_target.value}"),
        cefrStart=cefr_start,
        cefrTarget=cefr_target,
        summary=str(raw.get("summary") or "Plan de aprendizaje personalizado por Dr. English."),
        generatedByModel=deployment,
        modules=modules,
    )


async def generate_plan_with_ai(
    profile: dict[str, Any],
    assessment: dict[str, Any],
) -> tuple[LearningPlanCreate, bool]:
    """Generate a personalized learning plan using Azure OpenAI.

    Returns (LearningPlanCreate, is_stub).
    is_stub=True when AI was not available and the rule-based fallback was used.
    """
    settings = get_settings()
    if not settings.azure_openai_is_configured:
        return (generate_plan_for_profile(profile), True)

    try:
        from app.core.azure_openai import get_async_azure_openai_client

        client = get_async_azure_openai_client()
        deployment = get_foundry_deployments().text

        response = await client.chat.completions.create(
            model=deployment,
            messages=[
                {
                    "role": "system",
                    "content": "You are Dr. English, an expert curriculum designer. Respond with valid JSON only.",
                },
                {"role": "user", "content": _build_plan_prompt(profile, assessment)},
            ],
            response_format={"type": "json_object"},
            temperature=0.5,
            max_tokens=1600,
        )

        raw: dict[str, Any] = json.loads(response.choices[0].message.content)
        plan = _parse_ai_plan(raw, profile, assessment, deployment)
        return (plan, False)

    except Exception:
        logger.exception("generate_plan_with_ai: AI call failed, falling back to stub")
        return (generate_plan_for_profile(profile), True)
