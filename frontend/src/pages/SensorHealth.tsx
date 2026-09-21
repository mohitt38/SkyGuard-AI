import { useEffect, useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { api } from "../services/api";
import type { SensorHealth } from "../types/api";
import { formatNumber, formatTime } from "../utils/format";
import { readLiveStation } from "../utils/liveStation";

export function SensorHealthPage() {
  const [station, setStation] = useState(readLiveStation() || "AWS_001");
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [error, setError] = useState<string | null>(null);

  function load(next = station) {
    api
      .healthFor(next)
      .then(setHealth)
      .catch((err: Error) => {
        setHealth(null);
        setError(err.message);
      });
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <section>
      <PageHeader
        eyebrow="Reliability"
        title="Sensor Health"
        lead="Analytical indicator only. A low score is not proof of hardware damage."
      />
      <form
        className="toolbar"
        onSubmit={(event) => {
          event.preventDefault();
          setError(null);
          load(station);
        }}
      >
        <label>
          Station
          <input value={station} onChange={(e) => setStation(e.target.value)} />
        </label>
        <button type="submit">Refresh</button>
      </form>
      {error && <p className="error">{error}</p>}
      {health && (
        <div className="grid-4">
          <article className="stat">
            <h3>Health score</h3>
            <div className="score-block">
              <div className="score-ring" style={{ ["--score" as string]: health.health_score }}>
                <strong>{health.health_score}</strong>
              </div>
              <p>/100</p>
            </div>
          </article>
          <article className="stat">
            <h3>Anomaly rate</h3>
            <p>{formatNumber(health.anomaly_rate * 100, 2)}%</p>
          </article>
          <article className="stat">
            <h3>Missing rate</h3>
            <p>{formatNumber(health.missing_rate * 100, 2)}%</p>
          </article>
          <article className="stat">
            <h3>Trend</h3>
            <p>{health.trend}</p>
          </article>
          <article className="stat">
            <h3>Frozen events</h3>
            <p>{health.frozen_event_count}</p>
          </article>
          <article className="stat">
            <h3>Spike count</h3>
            <p>{health.spike_count}</p>
          </article>
          <article className="stat">
            <h3>Observations</h3>
            <p>{health.observation_count}</p>
          </article>
          <article className="stat">
            <h3>Window</h3>
            <p className="muted">
              {formatTime(health.window_start)} — {formatTime(health.window_end)}
            </p>
          </article>
        </div>
      )}
      {health?.warning && <p className="warn-box">{health.warning}</p>}
    </section>
  );
}
