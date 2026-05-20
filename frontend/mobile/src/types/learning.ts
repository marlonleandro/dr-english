export type CefrLevel = "A1" | "A2" | "B1" | "B2" | "C1" | "C2";

export type CorrectionStyle = "immediate" | "gentle" | "end" | "mixed";

export type TutorStyle = "calm" | "energetic" | "direct" | "patient" | "challenging";

export type LearnerProfile = {
  name: string;
  age: string;
  nativeLanguage: string;
  country: string;
  currentLevel: CefrLevel;
  targetLevel: CefrLevel;
  weeklyMinutes: string;
  correctionStyle: CorrectionStyle;
  profession: string;
  industry: string;
  role: string;
  workSituations: string[];
  technicalVocabulary: string;
  hobbies: string[];
  preferredTopics: string;
  avoidedTopics: string;
  tutorStyle: TutorStyle;
};

export type WeeklyModule = {
  week: number;
  title: string;
  speakingGoal: string;
  listeningGoal: string;
  grammarFocus: string;
  professionalScenario: string;
  hobbyPrompt: string;
};

export type LearningPlan = {
  cefrEstimate: CefrLevel;
  confidence: number;
  summary: string;
  modules: WeeklyModule[];
};

export type FeedbackItem = {
  title: string;
  original: string;
  improved: string;
  explanation: string;
};

export type SessionReport = {
  minutes: number;
  fluencyScore: number;
  listeningScore: number;
  confidenceScore: number;
  nextPractice: string;
  feedback: FeedbackItem[];
};
