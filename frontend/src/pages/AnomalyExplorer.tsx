import { useEffect, useState } from "react";

import { AnomalyCard } from "../components/AnomalyCard";
import { PageHeader } from "../components/PageHeader";
import { StatusPill } from "../components/StatusPill";
import { api } from "../services/api";
import type { AnomalyEvent } from "../types/api";
import { formatConfidence, formatTime } from "../utils/format";

function severityTone(severity: string): "ok" | "warn" | "danger" | "info" {
  if (severity === "CRITICAL" || severity === "HIGH") return "danger";
  if (severity === "MEDIUM") return "warn";
  return "info";
}

export function AnomalyExplorerPage() {
  const [items, setItems] = useState<AnomalyEvent[]>([]);
  const [total, setTotal] = useState(0);
  const [station, setStation] = useState("AWS_001");
  const [type, setType] = useState("");
  const [severity, setSeverity] = useState("");
  const [minConfidence, setMinConfidence] = useState("");
  const [error, setError] = useState<string | null>(null);

  function load() {
    api
      .anomalies({
        station_id: station || undefined,
        anomaly_type: type || undefined,
        severity: severity || undefined,
        min_confidence: minConfidence ? Number(minConfidence) : undefined,
        limit: 50,
      })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((err: Error) => setError(err.message));
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <section>
      <PageHeader
        eyebrow="Events"
        title="Anomaly Explorer"
        lead="Filter stored alerts by station, type, severity, and confidence."
      />
      <form
        className="toolbar"
        onSubmit={(event) => {
          event.preventDefault();
          load();
        }}
      >
        <label>
          Station
          <input value={station} onChange={(e) => setStation(e.target.value)} />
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
      </form>
      {error && <p className="error">{error}</p>}
      <p className="muted">{total} matching events</p>
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Type</th>
              <th>Severity</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{formatTime(item.timestamp)}</td>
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
      {items[0] && <AnomalyCard anomaly={items[0]} />}
    </section>
  );
}
