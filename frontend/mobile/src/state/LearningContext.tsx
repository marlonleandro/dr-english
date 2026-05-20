import { PropsWithChildren, createContext, useContext, useMemo, useState } from "react";
import { defaultProfile } from "@/data/defaultProfile";
import { buildPreviewPlan, previewReport } from "@/data/mockLearningPlan";
import { LearnerProfile, LearningPlan, SessionReport } from "@/types/learning";

type LearningContextValue = {
  profile: LearnerProfile;
  plan: LearningPlan;
  report: SessionReport;
  updateProfile: (profile: LearnerProfile) => void;
  updatePlan: (plan: LearningPlan) => void;
  updateReport: (report: SessionReport) => void;
};

const LearningContext = createContext<LearningContextValue | null>(null);

export function LearningProvider({ children }: PropsWithChildren) {
  const [profile, setProfile] = useState(defaultProfile);
  const [plan, setPlan] = useState(() => buildPreviewPlan(defaultProfile));
  const [report, setReport] = useState(previewReport);

  const value = useMemo(
    () => ({
      profile,
      plan,
      report,
      updateProfile: setProfile,
      updatePlan: setPlan,
      updateReport: setReport
    }),
    [profile, plan, report]
  );

  return <LearningContext.Provider value={value}>{children}</LearningContext.Provider>;
}

export function useLearning() {
  const context = useContext(LearningContext);
  if (!context) {
    throw new Error("useLearning must be used inside LearningProvider");
  }
  return context;
}
