import type {
  AnomalyEvent,
  EvaluationSummary,
  IngestResponse,
  ModelInfo,
  Observation,
  SensorHealth,
  TimelinePoint,
} from "../types/api";

export const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });
  const text = await response.text();
  const looksLikeHtml = /^\s*</.test(text);
  if (looksLikeHtml) {
    throw new Error("API is not connected. The site received a web page instead of data.");
  }
  let parsed: unknown = null;
  if (text) {
    try {
      parsed = JSON.parse(text);
    } catch {
      throw new Error(text.slice(0, 180) || response.statusText);
    }
  }
  if (!response.ok) {
    const detail =
      parsed && typeof parsed === "object" && "detail" in parsed
        ? String((parsed as { detail?: string }).detail)
        : response.statusText;
    throw new Error(detail);
  }
  return parsed as T;
}

export const api = {
  health: () => request<{ status: string; model_loaded: boolean }>("/health"),
  stations: () => request<string[]>("/api/v1/sensors"),
  replaySession: () =>
    request<Array<Omit<Observation, "id" | "ingestion_status">>>("/api/v1/replay/session", { method: "POST" }),
  observations: (stationId?: string) =>
    request<{ items: Observation[]; total: number }>(
      `/api/v1/observations?limit=200${stationId ? `&station_id=${encodeURIComponent(stationId)}` : ""}`,
    ),
  anomalies: (params: Record<string, string | number | undefined> = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") query.set(key, String(value));
    });
    return request<{ items: AnomalyEvent[]; total: number }>(`/api/v1/anomalies?${query}`);
  },
  healthFor: (stationId: string) =>
    request<SensorHealth>(`/api/v1/sensors/${encodeURIComponent(stationId)}/health`),
  timeline: (stationId: string) =>
    request<{ station_id: string; points: TimelinePoint[] }>(
      `/api/v1/sensors/${encodeURIComponent(stationId)}/timeline?limit=2000`,
    ),
  startReplay: (body: Record<string, unknown> = {}) =>
    request<{ status: string; mode: string; rows_queued: number }>("/api/v1/replay/start", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  stopReplay: () => request<{ status: string }>("/api/v1/replay/stop", { method: "POST" }),
  evaluation: () => request<EvaluationSummary>("/api/v1/evaluation/summary"),
  modelInfo: () => request<ModelInfo>("/api/v1/model/info"),
  postObservation: (payload: Record<string, unknown>) =>
    request<IngestResponse>("/api/v1/observations", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  fetchLiveWeather: (payload?: { latitude?: number; longitude?: number; city?: string }) =>
    request<IngestResponse>("/api/v1/weather/live", {
      method: "POST",
      body: JSON.stringify(payload ?? {}),
    }),
  showSampleFault: () =>
    request<IngestResponse>("/api/v1/weather/demo-fault", {
      method: "POST",
    }),
};

export function websocketUrl(): string {
  if (API_BASE) {
    return `${API_BASE.replace(/^http/, "ws")}/api/v1/stream`;
  }
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  return `${protocol}://${window.location.host}/api/v1/stream`;
}
