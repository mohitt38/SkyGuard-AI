import { useEffect, useState } from "react";

import { AlertBanner } from "../components/AlertBanner";
import { AnomalyCard } from "../components/AnomalyCard";
import { PageHeader } from "../components/PageHeader";
import { ReadingStrip } from "../components/ReadingStrip";
import { api } from "../services/api";
import type { AnomalyEvent, ModelInfo, Observation, SensorHealth } from "../types/api";
import { formatAge } from "../utils/format";
import { readLiveStation } from "../utils/liveStation";
import { stationDisplayName } from "../utils/station";

export function OverviewPage() {
  const [status, setStatus] = useState<string>("checking");
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [latest, setLatest] = useState<Observation | null>(null);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [anomaly, setAnomaly] = useState<AnomalyEvent | null>(null);
  const [station, setStation] = useState<string>("—");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const savedLive = readLiveStation();
    Promise.all([
      api.health(),
      api.modelInfo(),
      api.observations(),
      savedLive ? api.observations(savedLive) : Promise.resolve({ items: [], total: 0 }),
      api.anomalies({ limit: 1 }),
    ])
      .then(async ([healthRes, modelRes, obsRes, liveRes, anomRes]) => {
        const fromList = obsRes.items.find((row) => row.station_id.startsWith("LIVE_")) ?? null;
        const latestObs = liveRes.items[0] ?? fromList ?? obsRes.items[0] ?? null;
        const activeStation = latestObs?.station_id ?? anomRes.items[0]?.station_id ?? "—";
        setStatus(healthRes.status);
        setModel(modelRes);
        setLatest(latestObs);
        setAnomaly(anomRes.items[0] ?? null);
        setStation(activeStation);
        if (activeStation !== "—") {
          try {
            setHealth(await api.healthFor(activeStation));
          } catch {
            setHealth(null);
          }
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <section>
      <PageHeader title="Overview" lead="Latest T / P / RH, station health, and the most recent alert." />
      {error && <p className="error">{error}</p>}
      <div className="grid-3">
        <article className="stat">
          <h3>Station</h3>
          <p>{stationDisplayName(station)}</p>
          <p className="muted mono">{station}</p>
        </article>
        <article className="stat">
          <h3>Sensor health</h3>
          <div className="score-block">
            <div className="score-ring" style={{ ["--score" as string]: health?.health_score ?? 0 }}>
              <strong>{health ? health.health_score : "—"}</strong>
            </div>
            <p className="muted">{health?.trend ?? "No score this session"}</p>
          </div>
        </article>
        <article className="stat">
          <h3>Last update</h3>
          <p>{latest ? formatAge(latest.timestamp) : "—"}</p>
          <p className="muted">{status === "ok" ? "API online" : status}</p>
        </article>
      </div>
      {latest ? (
        <section>
          <h3 className="section-title">Current reading</h3>
          <ReadingStrip
            temperature={latest.temperature_c}
            pressure={latest.pressure_hpa}
            humidity={latest.humidity_pct}
            stationId={latest.station_id}
            timestamp={latest.timestamp}
          />
        </section>
      ) : (
        <article className="panel">
          <h3>No observation in this session</h3>
          <p className="muted">Fetch city weather or run a replay on Live Monitor.</p>
        </article>
      )}
      {anomaly ? (
        <>
          <AlertBanner anomaly={anomaly} />
          <AnomalyCard anomaly={anomaly} />
        </>
      ) : (
        <article className="panel">
          <h3>Alerts</h3>
          <p className="muted">No stored alert. A healthy city feed is often empty here.</p>
        </article>
      )}
      {model && !model.loaded ? (
        <p className="muted footnote">Isolation Forest artifact is not loaded on this host. Rule and statistical layers still run.</p>
      ) : null}
    </section>
  );
}
