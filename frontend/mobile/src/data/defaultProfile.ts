import { LearnerProfile } from "@/types/learning";

export const defaultProfile: LearnerProfile = {
  name: "",
  age: "",
  nativeLanguage: "Español",
  country: "Peru",
  currentLevel: "A2",
  targetLevel: "B2",
  weeklyMinutes: "90",
  correctionStyle: "mixed",
  profession: "",
  industry: "",
  role: "",
  workSituations: ["meetings", "presentations"],
  technicalVocabulary: "",
  hobbies: [],
  preferredTopics: "",
  avoidedTopics: "",
  tutorStyle: "patient"
};
