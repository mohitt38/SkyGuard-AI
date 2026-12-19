import { mergeHistory, remember, savedAlerts, savedHealth, savedReadings, savedStations } from "./stationHistory";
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
  stations: async () => {
    const [server, saved] = await Promise.all([request<string[]>("/api/v1/sensors"), savedStations()]);
    return [...new Set([...server, ...saved])];
  },
  replaySession: () =>
    request<Array<Omit<Observation, "id" | "ingestion_status">>>("/api/v1/replay/session", { method: "POST" }),
  observations: async (stationId?: string) => {
    const query = new URLSearchParams({ limit: "200" });
    if (stationId) query.set("station_id", stationId);
    const [remote, saved] = await Promise.all([
      request<{ items: Observation[]; total: number }>("/api/v1/observations?" + query),
      savedReadings(stationId),
    ]);
    return mergeHistory(remote, saved, 200);
  },
  anomalies: async (params: Record<string, string | number | undefined> = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") query.set(key, String(value));
    });
    const [remote, local] = await Promise.all([
      request<{ items: AnomalyEvent[]; total: number }>("/api/v1/anomalies?" + query),
      savedAlerts(params.station_id ? String(params.station_id) : undefined),
    ]);
    const saved = local.filter((event) =>
      (!params.anomaly_type || event.anomaly_type === params.anomaly_type) &&
      (!params.severity || event.severity === params.severity) &&
      (!params.min_confidence || event.confidence_score >= Number(params.min_confidence)) &&
      (!params.start || Date.parse(event.timestamp) >= Date.parse(String(params.start))) &&
      (!params.end || Date.parse(event.timestamp) <= Date.parse(String(params.end)))
    );
    return mergeHistory(remote, saved, Number(params.limit ?? 200));
  },
  healthFor: async (stationId: string) => {
    const cached = await savedHealth(stationId);
    const remote = await request<SensorHealth | null>(
      "/api/v1/sensors/" + encodeURIComponent(stationId) + "/health" + (cached ? "?optional=true" : ""),
    );
    if (!remote && !cached) throw new Error("No health history for this station.");
    if (!remote || (cached?.window_end && remote.window_end && Date.parse(cached.window_end) > Date.parse(remote.window_end))) {
      return cached!;
    }
    return remote;
  },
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
    }).then(remember),
  fetchLiveWeather: (payload?: { latitude?: number; longitude?: number; city?: string }) =>
    request<IngestResponse>("/api/v1/weather/live", {
      method: "POST",
      body: JSON.stringify(payload ?? {}),
    }).then(remember),
  showSampleFault: () =>
    request<IngestResponse>("/api/v1/weather/demo-fault", {
      method: "POST",
    }).then(remember),
};

export function websocketUrl(): string {
  if (API_BASE) {
    return `${API_BASE.replace(/^http/, "ws")}/api/v1/stream`;
  }
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  return `${protocol}://${window.location.host}/api/v1/stream`;
}
