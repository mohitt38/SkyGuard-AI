import { useEffect, useState } from "react";

import { AnomalyCard } from "../components/AnomalyCard";
import { PageHeader } from "../components/PageHeader";
import { StatusPill } from "../components/StatusPill";
import { api } from "../services/api";
import type { AnomalyEvent } from "../types/api";
import { formatConfidence, formatTime } from "../utils/format";
import { isLiveStation, readLiveStation } from "../utils/liveStation";

function severityTone(severity: string): "ok" | "warn" | "danger" | "info" {
  if (severity === "CRITICAL" || severity === "HIGH") return "danger";
  if (severity === "MEDIUM") return "warn";
  return "info";
}

export function AnomalyExplorerPage() {
  const [items, setItems] = useState<AnomalyEvent[]>([]);
  const [total, setTotal] = useState(0);
  const [station, setStation] = useState("");
  const [stations, setStations] = useState<string[]>([]);
  const [type, setType] = useState("");
  const [severity, setSeverity] = useState("");
  const [minConfidence, setMinConfidence] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  async function load(nextStation = station) {
    setError(null);
    const res = await api.anomalies({
      station_id: nextStation || undefined,
      anomaly_type: type || undefined,
      severity: severity || undefined,
      min_confidence: minConfidence ? Number(minConfidence) : undefined,
      limit: 50,
    });
    setItems(res.items);
    setTotal(res.total);
  }

  useEffect(() => {
    let cancelled = false;
    async function boot() {
      try {
        const [obs, events] = await Promise.all([api.observations(), api.anomalies({ limit: 50 })]);
        const known = new Set<string>();
        const saved = readLiveStation();
        if (saved) known.add(saved);
        obs.items.forEach((row) => known.add(row.station_id));
        events.items.forEach((row) => known.add(row.station_id));
        const liveFromData = obs.items.find((row) => isLiveStation(row.station_id))?.station_id;
        const next = saved || liveFromData || "";
        const options = [...known].sort((a, b) => {
          if (a === next) return -1;
          if (b === next) return 1;
          if (isLiveStation(a) && !isLiveStation(b)) return -1;
          if (!isLiveStation(a) && isLiveStation(b)) return 1;
          return a.localeCompare(b);
        });
        if (cancelled) return;
        setStations(options);
        setStation(next);
        setReady(true);
        await load(next);
      } catch (err) {
        if (!cancelled) {
          setError((err as Error).message);
          setReady(true);
        }
      }
    }
    void boot();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <section>
      <PageHeader
        eyebrow="Events"
        title="Anomaly Explorer"
        lead={
          station
            ? `Alerts for ${station}. City weather is often empty here because a healthy feed should not raise faults.`
            : "Alerts for every stored station. Fetch live weather first to focus on your location."
        }
      />
      <form
        className="toolbar filters"
        onSubmit={(event) => {
          event.preventDefault();
          void load(station);
        }}
      >
        <label>
          Station
          <input
            list="station-options"
            value={station}
            onChange={(e) => setStation(e.target.value)}
            placeholder="All stations"
          />
          <datalist id="station-options">
            {stations.map((id) => (
              <option key={id} value={id} />
            ))}
          </datalist>
        </label>
        <label>
          Type
          <select value={type} onChange={(e) => setType(e.target.value)}>
            <option value="">Any</option>
            <option>SPIKE</option>
            <option>FROZEN_VALUE</option>
            <option>COMMUNICATION_ERROR</option>
            <option>RANGE_VIOLATION</option>
            <option>PHYSICAL_INCONSISTENCY</option>
            <option>MULTIVARIATE_ANOMALY</option>
            <option>SPATIAL_INCONSISTENCY</option>
          </select>
        </label>
        <label>
          Severity
          <select value={severity} onChange={(e) => setSeverity(e.target.value)}>
            <option value="">Any</option>
            <option>LOW</option>
            <option>MEDIUM</option>
            <option>HIGH</option>
            <option>CRITICAL</option>
          </select>
        </label>
        <label>
          Min confidence
          <input value={minConfidence} onChange={(e) => setMinConfidence(e.target.value)} />
        </label>
        <button type="submit">Apply</button>
        <button
          type="button"
          className="secondary"
          onClick={() => {
            setStation("");
            void load("");
          }}
        >
          All stations
        </button>
      </form>
      {error && <p className="error">{error}</p>}
      {!ready ? (
        <p className="muted">Loading…</p>
      ) : (
        <p className="muted">
          {total} matching events
          {station ? ` · ${station}` : " · all stations"}
        </p>
      )}
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Station</th>
              <th>Type</th>
              <th>Severity</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{formatTime(item.timestamp)}</td>
                <td>{item.station_id}</td>
                <td>{item.anomaly_type}</td>
                <td>
                  <StatusPill label={item.severity} tone={severityTone(item.severity)} />
                </td>
                <td>{formatConfidence(item.confidence_score)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {items[0] ? (
        <AnomalyCard anomaly={items[0]} />
      ) : (
        ready && (
          <article className="panel">
            <h3>No alerts for this filter</h3>
            <p className="muted">
              {isLiveStation(station)
                ? `${station} is live city weather. A clean feed should not fill this list. Click Show sample fault on Live Monitor, or All stations to see DEMO_FAULT / replay alerts.`
                : "Fetch live weather on Live Monitor, or Show sample fault to create a demonstration alert."}
            </p>
          </article>
        )
      )}
    </section>
  );
}
