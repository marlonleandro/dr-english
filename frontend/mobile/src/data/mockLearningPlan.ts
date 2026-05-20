import { LearnerProfile, LearningPlan, SessionReport } from "@/types/learning";

export function buildPreviewPlan(profile: LearnerProfile): LearningPlan {
  const profession = profile.profession || "tu profesion";
  const hobby = profile.hobbies[0] || "un tema que disfrutes";

  return {
    cefrEstimate: profile.currentLevel,
    confidence: 72,
    summary: `Dr. English empezara con conversaciones simples sobre ${profession}, luego subira la dificultad hacia reuniones, explicaciones tecnicas y opiniones profesionales.`,
    modules: [
      {
        week: 1,
        title: "Presentarte con seguridad",
        speakingGoal: `Explicar quien eres, que haces y que problema resuelves como profesional de ${profession}.`,
        listeningGoal: "Entender preguntas lentas sobre tu trabajo y responder con frases completas.",
        grammarFocus: "Presente simple y conectores basicos.",
        professionalScenario: "Una llamada corta de presentacion con un colega extranjero.",
        hobbyPrompt: `Hablar de ${hobby} para practicar respuestas naturales.`
      },
      {
        week: 2,
        title: "Describir tareas y problemas",
        speakingGoal: "Contar prioridades, bloqueos y avances sin traducir palabra por palabra.",
        listeningGoal: "Reconocer instrucciones y pedidos frecuentes en contexto laboral.",
        grammarFocus: "Pasado simple y frases para pedir aclaracion.",
        professionalScenario: "Una reunion de seguimiento con preguntas inesperadas.",
        hobbyPrompt: "Comparar una rutina de trabajo con una rutina personal."
      },
      {
        week: 3,
        title: "Opinar y justificar",
        speakingGoal: "Dar una opinion breve y defenderla con una razon clara.",
        listeningGoal: "Captar contraste, acuerdo y desacuerdo en conversaciones reales.",
        grammarFocus: "Modal verbs: should, could, would.",
        professionalScenario: "Elegir una solucion y explicar el por que.",
        hobbyPrompt: "Recomendar una actividad o recurso a otra persona."
      }
    ]
  };
}

export const previewReport: SessionReport = {
  minutes: 7,
  fluencyScore: 64,
  listeningScore: 70,
  confidenceScore: 76,
  nextPractice: "Practica respuestas de 20 segundos usando: I usually, I am responsible for, and I need to clarify.",
  feedback: [
    {
      title: "Orden de palabras",
      original: "I explain to client the problem.",
      improved: "I explain the problem to the client.",
      explanation: "En ingles, el objeto directo suele ir antes de la persona que recibe la accion."
    },
    {
      title: "Respuesta mas natural",
      original: "I have fear to speak.",
      improved: "I am afraid to speak, but I want to improve.",
      explanation: "Esta frase suena mas natural y mantiene un tono honesto y profesional."
    }
  ]
};
