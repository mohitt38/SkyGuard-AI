import { useEffect, useState } from "react";

import { AnomalyCard } from "../components/AnomalyCard";
import { PageHeader } from "../components/PageHeader";
import { ReadingStrip } from "../components/ReadingStrip";
import { StatusPill } from "../components/StatusPill";
import { api } from "../services/api";
import type { AnomalyEvent, ModelInfo, Observation, SensorHealth } from "../types/api";
import { formatTime } from "../utils/format";
import { readLiveStation } from "../utils/liveStation";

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
      <PageHeader
        eyebrow="Operations"
        title="Overview"
        lead="Station overview for temperature, atmospheric pressure, and relative humidity — live status, latest observation, and the most recent alert."
      />
      {error && <p className="error">{error}</p>}
      <div className="grid-4">
        <article className="stat">
          <h3>System</h3>
          <StatusPill label={status === "ok" ? "API online" : status} tone={status === "ok" ? "ok" : "warn"} />
        </article>
        <article className="stat">
          <h3>Active station</h3>
          <p>{station}</p>
          <p className="muted">Latest ingest</p>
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
          <div className="score-block">
            <div className="score-ring" style={{ ["--score" as string]: health?.health_score ?? 0 }}>
              <strong>{health ? health.health_score : "—"}</strong>
            </div>
            <p className="muted">{health?.trend ?? "no snapshot yet"}</p>
          </div>
        </article>
      </div>
      {latest ? (
        <section>
          <h3 className="section-title">Latest observation · {formatTime(latest.timestamp)}</h3>
          <ReadingStrip
            temperature={latest.temperature_c}
            pressure={latest.pressure_hpa}
            humidity={latest.humidity_pct}
          />
        </section>
      ) : (
        <article className="panel">
          <h3>Latest observation</h3>
          <p className="muted">
            No observations yet. Fetch live weather from Live Monitor, or start a replay.
          </p>
        </article>
      )}
      {anomaly ? (
        <AnomalyCard anomaly={anomaly} />
      ) : (
        <article className="panel">
          <h3>Current anomaly status</h3>
          <p>No stored anomaly yet.</p>
        </article>
      )}
    </section>
  );
}
