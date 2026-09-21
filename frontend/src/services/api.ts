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
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      /* keep status text */
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<{ status: string; model_loaded: boolean }>("/health"),
  observations: (stationId?: string) =>
    request<{ items: Observation[]; total: number }>(
      `/api/v1/observations?limit=200${stationId ? `&station_id=${stationId}` : ""}`,
    ),
  anomalies: (params: Record<string, string | number | undefined> = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") query.set(key, String(value));
    });
    return request<{ items: AnomalyEvent[]; total: number }>(`/api/v1/anomalies?${query}`);
  },
  healthFor: (stationId: string) => request<SensorHealth>(`/api/v1/sensors/${stationId}/health`),
  timeline: (stationId: string) =>
    request<{ station_id: string; points: TimelinePoint[] }>(
      `/api/v1/sensors/${stationId}/timeline?limit=2000`,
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
  fetchLiveWeather: (coords?: { latitude: number; longitude: number }) =>
    request<IngestResponse>("/api/v1/weather/live", {
      method: "POST",
      body: JSON.stringify(coords ?? {}),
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
