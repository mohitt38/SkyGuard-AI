import type { AnomalyEvent } from "../types/api";
import { anomalyTitle, evidenceFlags, formatConfidence, formatNumber } from "../utils/format";
import { StatusPill } from "./StatusPill";

function severityTone(severity: string): "ok" | "warn" | "danger" | "info" {
  if (severity === "CRITICAL" || severity === "HIGH") return "danger";
  if (severity === "MEDIUM") return "warn";
  return "info";
}

interface Props {
  anomaly: AnomalyEvent;
}

export function AnomalyCard({ anomaly }: Props) {
  const evidence = evidenceFlags(anomaly.detector_evidence);
  return (
    <article className="anomaly-card" data-testid="anomaly-card" data-severity={anomaly.severity}>
      <header>
        <h3>Anomaly: {anomalyTitle(anomaly.anomaly_type)}</h3>
        <StatusPill label={anomaly.severity} tone={severityTone(anomaly.severity)} />
      </header>
      <dl>
        <div>
          <dt>Confidence</dt>
          <dd>
            {formatConfidence(anomaly.confidence_score)} Anomaly Confidence Score
            <div className="confidence-track">
              <div
                className="confidence-fill"
                style={{ width: `${Math.max(0, Math.min(100, anomaly.confidence_score ?? 0))}%` }}
              />
            </div>
          </dd>
        </div>
        <div>
          <dt>Observation</dt>
          <dd>
            {formatNumber(anomaly.temperature_c)}°C · {formatNumber(anomaly.pressure_hpa)} hPa ·{" "}
            {formatNumber(anomaly.humidity_pct)}%
          </dd>
        </div>
        <div>
          <dt>Reason</dt>
          <dd>{anomaly.explanation}</dd>
        </div>
        {evidence.length > 0 && (
          <div>
            <dt>Evidence</dt>
            <dd>
              <ul>
                {evidence.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </dd>
          </div>
        )}
        <div>
          <dt>Suggested value</dt>
          <dd>
            T {formatNumber(anomaly.suggested_temperature)}°C · P{" "}
            {formatNumber(anomaly.suggested_pressure)} hPa · RH{" "}
            {formatNumber(anomaly.suggested_humidity)}%
            <div className="muted">
              Status: Estimated correction
              {anomaly.correction_method ? ` (${anomaly.correction_method})` : ""}
            </div>
          </dd>
        </div>
      </dl>
    </article>
  );
}
