import {
  demoAssessmentFor,
  demoCases,
  demoEvals,
  demoModelMetrics,
  demoSummary,
  demoUsers,
} from "./demo-data";
import type { Assessment, CaseRecord, EvalReport, ModelMetrics, Summary, UserRecord } from "./types";

const API_BASE = process.env.PREVIA_API_URL ?? "http://127.0.0.1:8000";

async function request<T>(path: string, fallback: T, init?: RequestInit): Promise<T> {
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      cache: "no-store",
      ...init,
      headers: {
        "content-type": "application/json",
        ...(init?.headers ?? {}),
      },
    });
    if (!response.ok) return fallback;
    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export function apiBase(): string {
  return API_BASE;
}

export async function getSummary(): Promise<Summary> {
  return request<Summary>("/population/summary?sample_size=2000", demoSummary);
}

export async function getUsers(): Promise<UserRecord[]> {
  return request<UserRecord[]>("/users", demoUsers);
}

export async function getCases(status?: string): Promise<CaseRecord[]> {
  const query = status ? `?status=${encodeURIComponent(status)}` : "";
  return request<CaseRecord[]>(`/cases${query}`, demoCases);
}

export async function getCase(id: string | number): Promise<CaseRecord | null> {
  const numeric = Number(id);
  const fallback = demoCases.find((item) => item.id === numeric) ?? demoCases[0] ?? null;
  return request<CaseRecord | null>(`/cases/${id}`, fallback);
}

export async function getAssessment(personId: string): Promise<Assessment> {
  return request<Assessment>(
    "/assess",
    demoAssessmentFor(personId),
    {
      method: "POST",
      body: JSON.stringify({ person_id: personId, language: "en" }),
    },
  );
}

export async function getModelMetrics(): Promise<ModelMetrics> {
  return request<ModelMetrics>("/metrics", demoModelMetrics);
}

export async function getEvals(): Promise<EvalReport> {
  return request<EvalReport>("/evals/latest", demoEvals);
}

export async function getHealth(): Promise<{ status: string; active_model?: string; data_loaded?: boolean }> {
  return request("/health", { status: "demo", active_model: "logistic_regression", data_loaded: true });
}

export async function getWorkspace(name: string): Promise<{
  user: UserRecord;
  cases: CaseRecord[];
  stats: { total: number; high: number; open: number; notes: number; meanEngagement: number };
}> {
  const [users, cases] = await Promise.all([getUsers(), getCases()]);
  const decoded = decodeURIComponent(name).toLowerCase();
  const user =
    users.find(
      (item) =>
        item.name.toLowerCase().replace(/\s+/g, "-") === decoded ||
        item.email.toLowerCase().startsWith(decoded) ||
        String(item.id) === decoded,
    ) ?? users.find((item) => item.role === "practitioner") ?? demoUsers[1];

  const owned = cases.filter((item) => item.owner_id === user.id || item.owner_name === user.name);
  const selected = owned.length > 0 ? owned : cases;
  return {
    user,
    cases: selected,
    stats: {
      total: selected.length,
      high: selected.filter((item) => item.priority === "high").length,
      open: selected.filter((item) => item.status === "open" || item.status === "in_review").length,
      notes: selected.reduce((sum, item) => sum + (item.note_count ?? 0), 0),
      meanEngagement: 0.64,
    },
  };
}
