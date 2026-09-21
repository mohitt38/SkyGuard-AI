import { useEffect, useState } from "react";

import { AnomalyCard } from "../components/AnomalyCard";
import { StatusPill } from "../components/StatusPill";
import { api } from "../services/api";
import type { AnomalyEvent, ModelInfo, Observation, SensorHealth } from "../types/api";
import { formatNumber, formatTime } from "../utils/format";

const STATION = "AWS_001";

export function OverviewPage() {
  const [status, setStatus] = useState<string>("checking");
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [latest, setLatest] = useState<Observation | null>(null);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [anomaly, setAnomaly] = useState<AnomalyEvent | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      api.health(),
      api.modelInfo(),
      api.observations(STATION),
      api.anomalies({ station_id: STATION, limit: 1 }),
    ])
      .then(async ([healthRes, modelRes, obsRes, anomRes]) => {
        setStatus(healthRes.status);
        setModel(modelRes);
        setLatest(obsRes.items[0] ?? null);
        setAnomaly(anomRes.items[0] ?? null);
        try {
          setHealth(await api.healthFor(STATION));
        } catch {
          setHealth(null);
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <section>
      <h2>Overview</h2>
      <p className="lead">
        Local monitor for Automatic Weather Station temperature, pressure, and humidity. Hardware is
        not connected.
      </p>
      {error && <p className="error">{error}</p>}
      <div className="grid-4">
        <article className="stat">
          <h3>System</h3>
          <StatusPill label={status === "ok" ? "API online" : status} tone={status === "ok" ? "ok" : "warn"} />
        </article>
        <article className="stat">
          <h3>Active station</h3>
          <p>{STATION}</p>
          <p className="muted">Synthetic demo ID</p>
        </article>
        <article className="stat">
          <h3>Isolation Forest</h3>
          <StatusPill
            label={model?.loaded ? `loaded ${model.version ?? ""}` : "not trained"}
            tone={model?.loaded ? "ok" : "warn"}
          />
        </article>
        <article className="stat">
          <h3>Sensor health</h3>
          <p>{health ? `${health.health_score}/100` : "—"}</p>
          <p className="muted">{health?.trend ?? "no snapshot yet"}</p>
        </article>
      </div>
      <article className="panel">
        <h3>Latest observation</h3>
        {latest ? (
          <p>
            {formatTime(latest.timestamp)} · {formatNumber(latest.temperature_c)}°C ·{" "}
            {formatNumber(latest.pressure_hpa)} hPa · {formatNumber(latest.humidity_pct)}%
          </p>
        ) : (
          <p className="muted">No observations in the database yet. Start a replay from Live Monitor.</p>
        )}
      </article>
      {anomaly ? (
        <AnomalyCard anomaly={anomaly} />
      ) : (
        <article className="panel">
          <h3>Current anomaly status</h3>
          <p>No stored anomaly for {STATION}.</p>
        </article>
      )}
    </section>
  );
}
