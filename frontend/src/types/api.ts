export interface Observation {
  id: number;
  station_id: string;
  timestamp: string;
  temperature_c: number | null;
  pressure_hpa: number | null;
  humidity_pct: number | null;
  ingestion_status: string;
  is_anomaly?: boolean;
}

export interface AnomalyEvent {
  id: number;
  observation_id: number;
  station_id: string;
  timestamp: string;
  anomaly_type: string;
  severity: string;
  confidence_score: number;
  explanation: string;
  temperature_c: number | null;
  pressure_hpa: number | null;
  humidity_pct: number | null;
  suggested_temperature: number | null;
  suggested_pressure: number | null;
  suggested_humidity: number | null;
  correction_method: string | null;
  detector_evidence: Record<string, unknown>;
  created_at: string;
}

export interface SensorHealth {
  station_id: string;
  window_start: string | null;
  window_end: string | null;
  health_score: number;
  anomaly_rate: number;
  missing_rate: number;
  frozen_event_count: number;
  spike_count: number;
  observation_count: number;
  trend: string;
  warning: string | null;
}

export interface IngestResponse {
  observation: Observation;
  anomaly: AnomalyEvent | null;
  sensor_health: SensorHealth | null;
  processing_ms: number;
  mode?: string;
  recent_observations?: Observation[];
  recent_anomalies?: AnomalyEvent[];
}

export interface TimelinePoint {
  timestamp: string;
  temperature_c: number | null;
  pressure_hpa: number | null;
  humidity_pct: number | null;
  is_anomaly: boolean;
  anomaly_type: string | null;
  confidence_score: number | null;
}

export interface EvaluationSummary {
  dataset_id: string;
  seed: number;
  model_version: string | null;
  generated_at: string;
  injection_config: Record<string, unknown>;
  metrics: Record<string, unknown>;
  notes: string[];
}

export interface ModelInfo {
  loaded: boolean;
  model_name?: string | null;
  version?: string | null;
  trained_at?: string | null;
  dataset_id?: string | null;
  feature_list?: string[];
  configuration?: Record<string, unknown>;
  metrics?: Record<string, unknown>;
}
