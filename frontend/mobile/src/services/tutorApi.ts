import { LearnerProfile, LearningPlan, SessionReport } from "@/types/learning";
import { buildPreviewPlan, previewReport } from "@/data/mockLearningPlan";

const apiUrl = process.env.API_BASE_URL;

async function postJson<TResponse>(path: string, body: unknown): Promise<TResponse> {
  if (!apiUrl) {
    throw new Error("Missing API_BASE_URL");
  }

  const response = await fetch(`${apiUrl}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(body)
  });

  if (!response.ok) {
    throw new Error(`Request failed with ${response.status}`);
  }

  return response.json() as Promise<TResponse>;
}

export async function createLearningPlan(profile: LearnerProfile): Promise<LearningPlan> {
  try {
    return await postJson<LearningPlan>("/learning-plan", profile);
  } catch {
    return buildPreviewPlan(profile);
  }
}

export async function createSessionReport(profile: LearnerProfile): Promise<SessionReport> {
  try {
    return await postJson<SessionReport>("/session/report", { profile });
  } catch {
    return previewReport;
  }
}
